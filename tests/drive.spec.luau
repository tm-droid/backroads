--!strict
return function(T: any)
	local Drive = script.Parent.Parent.src.shared.Drive
	local Car, Specs, Steering, Cabin =
		require(Drive.Car), require(Drive.Specs), require(Drive.Steering), require(Drive.Cabin)
	local track = require(script.Parent.track)
	local DRY, WET, SNOW = { wet = 0, snow = 0 }, { wet = 1, snow = 0 }, { wet = 0, snow = 1 }
	local function new(name: string, surface: string?, weather: any?, slope: number?): any
		return track(Car, Specs[name], surface or "Tarmac", weather or DRY, slope)
	end
	local function within(value: number, low: number, high: number, what: string)
		print(("         %s: %.2f (want %g to %g)"):format(what, value, low, high))
		T.ok(
			value >= low and value <= high,
			("%s %.2f is outside %g to %g"):format(what, value, low, high)
		)
	end
	local function sprint(name: string, weather: any?): number
		local c = new(name, nil, weather)
		c.at(0, 1)
		c.controls.throttle = 1
		c.assists.traction = true
		c.run(60, function()
			return c.body.vf > 26.8
		end)
		return c.body.time
	end
	local function stop(name: string, weather: any?, abs: boolean): number
		local c = new(name, nil, weather)
		c.at(26.8, 4)
		c.run(1)
		c.body.vf = 26.8
		local x = c.body.x
		c.controls.brake, c.assists.abs = 1, abs
		c.run(40, function()
			return c.body.vf < 0.1
		end)
		return c.body.x - x
	end
	local function corner(name: string, weather: any?): number
		-- Hold 15 m/s and wind on lock slowly: the best sideways pull it reaches
		local c, best = new(name, nil, weather), 0
		c.at(15, 3)
		for i = 1, 60 * 14 do
			c.controls.steer = i / (60 * 14) * 0.6
			c.controls.throttle = math.clamp((15 - c.body.vf) * 0.5, 0, 0.6)
			c.step(1 / 60)
			if i > 60 then
				best = math.max(best, math.abs(c.body.ar) / 9.81)
			end
		end
		return best
	end

	T.test("0 to 60 mph is that of an ordinary early-90s car", function()
		within(sprint("Sedan"), 9.5, 13, "sedan seconds")
		within(sprint("Pickup"), 10, 14.5, "pickup seconds")
		within(sprint("Hatchback"), 12, 17.5, "hatchback seconds")
		within(sprint("Van"), 11.5, 17.5, "van seconds")
	end)
	T.test("with the automatic clutch the engine survives being stopped dead", function()
		for _, name in { "Sedan", "Pickup", "Hatchback", "Van" } do
			for _, speed in { 4, 9, 16 } do
				local c = new(name)
				c.at(speed, if speed > 10 then 2 else 1)
				c.controls.throttle = 0.4
				c.run(0.5)
				for _ = 1, 90 do -- up against a wall, foot still down
					c.body.vf = 0
					c.step(1 / 60)
				end
				T.ok(c.state.running, name .. " stalled when stopped from " .. speed .. " m/s")
				c.at(speed, 1)
				c.controls.throttle, c.controls.brake = 0, 1
				c.run(6)
				T.ok(c.state.running, name .. " stalled under hard braking")
			end
		end
	end)
	T.test("top speed is believable", function()
		local c = new("Sedan")
		c.at(35, 4)
		c.controls.throttle = 1
		c.run(90)
		within(c.body.vf * 2.237, 100, 122, "sedan mph")
	end)
	T.test("stopping from 60 mph: dry, wet, snow", function()
		within(stop("Sedan", DRY, true), 38, 50, "sedan dry metres")
		within(stop("Sedan", WET, true), 48, 68, "sedan wet metres")
		within(stop("Sedan", SNOW, true), 115, 175, "sedan snow metres")
		within(stop("Pickup", DRY, true), 40, 56, "pickup dry metres")
		within(stop("Hatchback", DRY, true), 39, 54, "hatchback dry metres")
		within(stop("Van", DRY, true), 42, 60, "van dry metres")
		T.ok(
			stop("Sedan", DRY, false) > stop("Sedan", DRY, true),
			"locked wheels should take longer"
		)
	end)
	T.test("winter tires shorten a stop on snow and cost a little on a dry road", function()
		local plain = stop("Hatchback", SNOW, true)
		local winter = stop("Hatchback", { wet = 0, snow = 1, winter = true }, true)
		within(winter / plain, 0.6, 0.75, "with winter tires, share of the way on snow")
		within(
			stop("Hatchback", { wet = 0, snow = 0, winter = true }, true)
				/ stop("Hatchback", nil, true),
			1.01,
			1.08,
			"the same on a dry road"
		)
	end)
	T.test(
		"a car on the hook is felt: slower away, longer to stop, tail down, front wheels light",
		function()
			local function pull(on: number, trail: number): (number, number, number, number)
				local c = new("Pickup")
				-- 3.95 m behind the model's middle, measured from the middle of the weight
				c.cargo = { on = on, trail = trail, ahead = -3.95 - 3.35 * (0.57 - 0.5), up = 0.4 }
				c.at(0, 1)
				c.controls.handbrake = 1
				c.run(4)
				local tail, nose =
					-(c.body.z - 1.91 * c.body.pitch), -(c.body.z + 1.44 * c.body.pitch)
				c.controls.handbrake, c.controls.throttle = 0, 1
				local began = c.body.time
				c.run(60, function()
					return c.body.vf > 20
				end)
				local away = c.body.time - began
				local x = c.body.x
				c.controls.throttle, c.controls.brake, c.assists.abs = 0, 1, true
				c.run(40, function()
					return c.body.vf < 0.1
				end)
				return away, c.body.x - x, tail, nose
			end
			local away, halt, tail, nose = pull(0, 0)
			local away2, halt2, tail2, nose2 = pull(1310 * 0.35, 1310 * 0.65)
			within(away2 / away, 1.35, 2.2, "times as long to 45 mph")
			within(halt2 / halt, 1.1, 1.9, "times as far to stop")
			within((tail2 - tail) * 100, 4, 13, "centimetres lower at the back")
			within((nose - nose2) * 100, 1, 7, "centimetres higher at the front")
		end
	)
	T.test("cornering grip", function()
		within(corner("Sedan"), 0.74, 0.92, "sedan dry g")
		within(corner("Pickup"), 0.62, 0.88, "pickup dry g")
		within(corner("Hatchback"), 0.7, 0.9, "hatchback dry g")
		within(corner("Van"), 0.55, 0.8, "van dry g")
		within(corner("Sedan", SNOW), 0.18, 0.32, "sedan snow g")
	end)
	T.test("body roll in a hard bend is visible but not silly", function()
		local c = new("Sedan")
		c.at(18, 3)
		c.controls.steer, c.controls.throttle = 0.14, 0.25
		c.run(3)
		within(math.abs(math.deg(c.body.roll)), 1.5, 5.5, "degrees")
	end)
	T.test("holds still on a 12% hill on the handbrake, then rolls when released", function()
		local c = new("Sedan", nil, nil, 0.12)
		c.controls.handbrake = 1
		c.controls.ignition = false
		c.run(3)
		local x = c.body.x
		c.run(5)
		within(math.abs(c.body.x - x), 0, 0.01, "metres crept")
		c.controls.handbrake = 0
		c.run(3)
		T.ok(c.body.vf < -1.5, "should roll back")
	end)
	T.test("comes to rest without shaking", function()
		local c = new("Sedan")
		c.at(12, 2)
		c.controls.brake = 0.6
		c.run(8)
		local worst = 0
		for _ = 1, 120 do
			c.step(1 / 60)
			worst = math.max(worst, math.abs(c.body.vf), math.abs(c.body.vr))
		end
		within(worst, 0, 0.01, "m/s left over")
	end)
	T.test("every engine catches on its starter", function()
		for kind in Specs do
			local c = new(kind)
			c.controls.starter = true
			T.ok(
				c.run(2, function()
					return c.state.running
				end),
				kind .. " should start within 2 s"
			)
		end
	end)
	T.test("starts on the key, stalls if the clutch is dropped at idle", function()
		local c = new("Sedan")
		c.assists.autoClutch, c.assists.autoGears = false, false
		c.controls.clutch, c.controls.starter = 1, true
		T.ok(
			c.run(3, function()
				return c.state.running
			end),
			"should start within 3 s"
		)
		c.controls.starter = false
		c.run(4)
		within(Car.rpm(c.state), 700, 1150, "cold idle rpm")
		c.state.heat = 88
		c.run(3)
		within(Car.rpm(c.state), 700, 860, "warm idle rpm")
		Car.shift(Specs.Sedan, c.state, 3)
		c.run(1)
		c.controls.clutch = 0
		c.controls.brake = 0.3
		c.run(1.5)
		T.ok(not c.state.running, "should stall in third")
	end)
	T.test(
		"a learner can pull away with the pedal: some throttle, clutch up over two seconds",
		function()
			local c = new("Sedan")
			c.at(0, 1)
			c.assists.autoClutch, c.assists.autoGears = false, false
			for i = 1, 150 do
				c.controls.clutch, c.controls.throttle = math.max(0, 1 - i / 120), 0.3
				c.step(1 / 60)
			end
			T.ok(c.state.running and c.body.vf > 1.5, "speed " .. c.body.vf)
		end
	)
	T.test("changes up when gentle, down when slowing, and does not hunt", function()
		local c, changes, last = new("Sedan"), 0, 1
		c.at(0, 1)
		for _ = 1, 60 * 60 do
			c.controls.throttle = math.clamp((22 - c.body.vf) * 0.15, 0, 0.5)
			c.step(1 / 60)
			if c.state.gear ~= last then
				changes += 1
				last = c.state.gear
			end
		end
		T.eq(c.state.gear >= 4, true, "gear")
		within(changes, 3, 5, "gear changes")
		c.controls.throttle, c.controls.brake = 0, 0.3
		c.run(15)
		T.ok(c.state.gear <= 2 and c.state.running, "should be in a low gear and running")
	end)
	T.test("full throttle on snow spins the wheels; four-wheel drive helps the pickup", function()
		local function go(four: boolean): (number, number)
			local c, slip = new("Pickup", nil, SNOW), 0
			c.at(0, 1)
			c.state.fourWheel, c.controls.throttle = four, 1
			for _ = 1, 360 do
				c.step(1 / 60)
				slip = math.max(slip, c.state.wheels[3].slip)
			end
			return c.body.vf, slip
		end
		local two, slip = go(false)
		local four = go(true)
		T.ok(slip > 2, "should spin, slip " .. slip)
		T.ok(four > two * 1.5, ("%.1f against %.1f m/s"):format(four, two))
	end)
	T.test("uses fuel like a real car", function()
		local c = new("Sedan")
		c.at(27, 5)
		local before = c.state.fuel
		for _ = 1, 60 * 120 do
			c.controls.throttle = math.clamp((27 - c.body.vf) * 0.5 + 0.2, 0, 1)
			c.step(1 / 60)
		end
		within(
			(before - c.state.fuel) / (c.body.x / 1000) * 100,
			5.5,
			9.5,
			"litres per 100 km at 60 mph"
		)
	end)
	T.test("one driven wheel on ice: the driving help gets it off soft grass", function()
		for _, name in { "Sedan", "Pickup", "Hatchback", "Van" } do
			local function climb(help: boolean): number
				local c = new(name, "Grass", DRY, 0.015)
				c.at(0, 1)
				c.under[if Specs[name].drive == "front" then 2 else 4] = "Ice"
				c.assists.traction, c.controls.throttle = help, 1
				c.run(6)
				return c.body.vf
			end
			within(climb(true), 0.8, 30, name .. " with help, m/s")
			T.ok(climb(false) < climb(true), name .. " should be worse off without help")
		end
	end)

	T.test("steady at uneven frame rates", function()
		for _, rate in { 20, 30, 60, 144 } do
			local c = new("Sedan")
			c.at(20, 4)
			c.controls.steer = 0.1
			for _ = 1, rate * 4 do
				c.step(1 / rate)
			end
			c.controls.brake, c.controls.steer = 1, 0
			for _ = 1, rate * 8 do
				c.step(1 / rate)
			end
			T.ok(
				math.abs(c.body.vf) < 0.05 and math.abs(c.body.z) < 0.1,
				`{rate} fps: {c.body.vf} m/s, height {c.body.z}`
			)
		end
	end)
	T.test("steering: less lock at speed, unwinds faster than it winds", function()
		local s = Specs.Sedan
		T.ok(Steering.limit(s, 5, 1) > 0.9 and Steering.limit(s, 30, 1) < 0.3)
		local on = Steering.step(s, 0, 1, 10, 0, 1, false, false, 0.05)
		local off = 0.5 - Steering.step(s, 0.5, 0, 10, 0, 1, false, false, 0.05)
		T.ok(off > on * 1.5 and on > 0)
	end)
	T.test(
		"mist: gathers in the wet, the blower or a window clears it, a dry day stays clear",
		function()
			local Mist = require(Drive.Mist)
			local function after(
				level: number,
				seconds: number,
				wet: number,
				hour: number,
				set: any
			): number
				local s: any = Cabin.new()
				s.key = 2
				for k, v in set do
					s[k] = v
				end
				local outside = Mist.outside(hour, wet, 0)
				for _ = 1, seconds do
					level = Mist.step(level, s, 85, outside, wet, 1, 1)
				end
				return level
			end
			T.ok(after(0, 90, 1, 10, { fan = 0 }) > 0.7, "rain, no blower")
			T.ok(after(1, 40, 1, 10, { fan = 4, temp = 4 }) < 0.05, "blower clears it")
			T.ok(after(1, 60, 1, 10, { fan = 0, windows = { 1, 0, 0, 0 } }) < 0.1, "open window")
			T.ok(after(0, 300, 0, 14, {}) < 0.05, "dry afternoon")
			T.ok(after(0, 300, 1, 10, {}) < 0.75, "as the car comes, in rain")
			T.ok(after(1, 40, 1, 10, { fan = 4, temp = 4, mode = 2 }) > 0.3, "blowing at the feet")
		end
	)
	T.test("cabin: indicator cancels after the turn, wipers park, bad input refused", function()
		local s = Cabin.new()
		T.ok(Cabin.apply(s, { kind = "key", value = 2 }, 0))
		T.ok(Cabin.apply(s, { kind = "indicator", value = 1 }, 10))
		T.ok(Cabin.lamps(s, false, 1).right and not Cabin.lamps(s, false, 1).left)
		Cabin.step(s, 0.4, 0.1)
		T.eq(s.indicator, 1)
		Cabin.step(s, 0, 0.1)
		T.eq(s.indicator, 0)
		Cabin.apply(s, { kind = "wipers", value = 2 }, 0)
		for _ = 1, 5 do
			Cabin.step(s, 0, 0.1)
		end
		T.ok(Cabin.wiper(s) > 0.5)
		Cabin.apply(s, { kind = "wipers", value = 0 }, 0)
		for _ = 1, 20 do
			Cabin.step(s, 0, 0.1)
		end
		T.eq(Cabin.wiper(s), 0)
		T.eq(Cabin.apply(s, { kind = "door", index = 1 }, 20), false, "door at speed")
		T.eq(Cabin.apply(s, { kind = "window", index = 9, value = 1 }, 0), false, "window 9")
		T.eq(Cabin.apply(s, { kind = "lights", value = 0 / 0 }, 0), false, "not a number")
		T.eq(Cabin.apply(s, { kind = "explode" }, 0), false)
		T.eq(Cabin.apply(s, { kind = "visor", index = 3 }, 0), false, "visor 3")
		T.ok(Cabin.apply(s, { kind = "visor", index = 2 }, 0))
		T.eq(s.visors[2], true)
		T.eq(s.visors[1], false)
	end)
	T.test("the road is felt: smooth tarmac hums, gravel shakes, grass throws you about", function()
		local Rough = require(Drive.Rough)
		-- How hard the seat shakes, m/s2, holding a speed; and the share of time a wheel is in the air
		local function shake(name: string, surface: string, speed: number): (number, number)
			local c = new(name, surface)
			c.rough = Rough
			c.at(speed, if speed > 20 then 4 else 2)
			local sum, n, air = 0, 0, 0
			for i = 1, 60 * 12 do
				c.controls.throttle = math.clamp((speed - c.body.vf) * 0.6, 0, 1)
				local before = c.body.vz
				c.step(1 / 60)
				if i > 90 then
					sum += ((c.body.vz - before) * 60) ^ 2
					n += 1
					for _, wheel in c.state.wheels do
						air += if (wheel.load or 1) <= 0 then 0.25 else 0
					end
				end
			end
			return math.sqrt(sum / n), air / n
		end
		for _, name in { "Sedan", "Pickup" } do
			local road, flying = shake(name, "Tarmac", 25)
			within(road, 0.25, 0.9, name .. " at 55 mph on tarmac")
			within(flying, 0, 0.001, "wheels in the air")
			within((shake(name, "Tarmac", 9)), 0.08, 0.5, name .. " at 20 mph in town")
			within((shake(name, "Gravel", 15)), 0.8, 2.4, name .. " at 33 mph on gravel")
			within((shake(name, "Grass", 8)), 1, 3.5, name .. " at 18 mph on grass")
		end
		local c = new("Sedan")
		c.rough = Rough
		c.run(3)
		within(math.abs(c.body.vz), 0, 0.002, "bounce while parked")
	end)
	T.test("wear is felt: longer stops, less grip, a pull to the right, more bounce", function()
		local function worn(what: any): any
			local c = new("Sedan")
			for k, v in what do
				c.condition[k] = v
			end
			c.at(25, 4)
			return c
		end
		-- Metres off the line after 100 m with the hands off the wheel
		local function drift(what: any, brake: number): number
			local c = worn(what)
			c.controls.brake = brake
			c.run(20, function()
				return c.body.x > 100 or c.body.vf < 3
			end)
			return c.body.y
		end
		within(math.abs(drift({}, 0)), 0, 0.05, "new car, metres to the side in 100 m")
		within(drift({ springs = 0.45 }, 0), 0.8, 4, "tired front end")
		within(drift({ springs = 0.1 }, 0), 2.5, 9, "ruined front end")
		within(drift({ springs = 0.45, drift = 0.5 }, 0), 0.4, 2, "tired, with the driving help")
		within(math.abs(drift({}, 0.5)), 0, 0.05, "new car, braking")
		within(drift({ brakes = 0.18 }, 0.5), 0.2, 3, "worn brakes, braking")
		local function halt(brakes: number): number
			local c = worn({ brakes = brakes })
			c.controls.brake = 0.6
			c.run(30, function()
				return c.body.vf < 0.1
			end)
			return c.body.x
		end
		within(halt(0.18) / halt(1), 1.25, 1.9, "stopping distance with worn brakes, against new")
	end)
	T.test("the mileage counter turns like number wheels", function()
		local Counter = require(Drive.Counter)
		local function read(count: number, many: number): string
			local out = {}
			for i, p in Counter.wheels(count, many) do
				out[i] = ("%.1f"):format(p)
			end
			return table.concat(out, " ")
		end
		T.eq(read(874126.5, 6), "8.0 7.0 4.0 1.0 2.0 6.5")
		T.eq(read(109.5, 4), "0.0 1.0 0.0 9.5")
		T.eq(read(199.9, 4), "0.0 1.5 9.5 9.9")
		T.eq(read(200, 4), "0.0 2.0 0.0 0.0")
	end)
end
