--!strict
return function(T: any)
	local Shared = script.Parent.Parent.src.shared
	local County = require(Shared.County)
	local Flow = require(Shared.County.Flow)
	local Signals = require(Shared.County.Signals)
	local Terrain = require(Shared.County.Terrain)
	T.test("traffic drives for ten minutes without crashing, jumping or jamming", function()
		local flow = Flow.new(County.lanes(), County.load(), 7)
		local eyes = { Vector3.new(80, 200, 0) }
		local function make()
			return { kind = "Sedan", long = 16.5, base = 9.5, paint = 1 }
		end
		local moved, stops, seen, hits, worst = 0, 0, {}, {}, 0
		local last: { [any]: Vector3 } = {}
		local dt = 0.1
		for tick = 1, 6000 do
			Flow.tend(flow, eyes, 26, make)
			Flow.step(flow, dt, tick * dt, {})
			for i, c in flow.cars do
				seen[c.id] = true
				moved += c.v * dt
				worst = math.max(worst, c.stuck)
				if c.v == 0 then
					stops += 1
				end
				local was = last[c]
				if was then
					local gap = (c.position - was).Magnitude
					assert(gap < c.v * dt + 3, `car {c.id} jumped {gap} studs at {c.position}`)
				end
				last[c] = c.position
				for k = i + 1, #flow.cars do
					local o = flow.cars[k]
					local far = c.position - o.position
					if far.Magnitude < 14 then
						-- Side by side in two lanes is fine; one inside the other is not
						local along = far:Dot(c.facing)
						local side = (far - c.facing * along).Magnitude
						if side < 5 and math.abs(along) < 13 then
							hits[c.id .. "/" .. o.id] =
								`{c.position} {c.lane} v {c.v} and {o.lane} v {o.v}`
						end
					end
				end
			end
		end
		local n, first = 0, ""
		for k, v in hits do
			n += 1
			first ..= "\n" .. k .. " " .. v
		end
		print(
			`   moved {math.round(moved * 0.28 / 1000)} km, standing {math.round(stops / 1560)}% of the time, longest wait {math.round(
				worst
			)} s, touches {n}`
		)
		assert(moved * 0.28 > 60000, "hardly moved")
		assert(n <= 2, `{n} pairs ran into each other: {first}`)
		assert(worst < 100, `someone waited {worst} s`)
	end)
	T.test("a school bus stops at houses, and everyone behind and in front waits for it", function()
		local flow = Flow.new(County.lanes(), County.load(), 11)
		local dice = 0
		local function make()
			dice += 1
			local bus = dice % 6 == 0
			return {
				kind = if bus then "Bus" else "Sedan",
				long = if bus then 38 else 16.5,
				base = if bus then 23 else 9.5,
				paint = 1,
				school = bus,
			}
		end
		local halts, passed, worst = 0, {}, 0
		local index, lost, elsewhere = County.load().model.index, 0, 0
		local was: { [any]: number } = {}
		local sides: { [any]: { [any]: number } } = {}
		for tick = 1, 4500 do
			Flow.tend(flow, { Vector3.new(80, 200, 0) }, 24, make)
			Flow.step(flow, 0.1, tick * 0.1, {})
			for _, bus in flow.cars do
				worst = math.max(worst, bus.stuck)
				if bus.school == 2 and was[bus] ~= 2 then
					halts += 1
					-- The server asks which road it stands on, to know who drove past it there
					local road = Terrain.road(index, bus.position.X, bus.position.Z)
					local ahead = Terrain.road(
						index,
						(bus.position + bus.facing * 60).X,
						(bus.position + bus.facing * 60).Z
					)
					lost += if road and road == ahead then 0 else 1
					elsewhere += if road ~= flow.lanes[bus.lane].road then 1 else 0
					sides[bus] = {}
				end
				was[bus] = bus.school or 0
				if bus.school ~= 2 then
					continue
				end
				for _, c in flow.cars do
					local to = c.position - bus.position
					local along = to:Dot(bus.facing)
					if
						c ~= bus
						and (to - bus.facing * along).Magnitude < 30
						and math.abs(along) < 120
					then
						local side = if along > 0 then 1 else -1
						-- One already beside it when the lamps came on may finish passing
						if sides[bus][c] == -side and bus.stuck > 5 then
							passed[`{c.id} past {bus.id} at {tick}`] = true
						end
						sides[bus][c] = side
					end
				end
			end
		end
		local n = 0
		for _ in passed do
			n += 1
		end
		print(`   {halts} stops at houses, {n} drove past, longest wait {math.round(worst)} s`)
		print(`   {lost} stood on no road, {elsewhere} already belonged to their next road`)
		assert(lost <= halts * 0.05, "a bus that stops on no road")
		assert(halts >= 5, "the bus hardly stops")
		assert(n == 0, `{n} drove past a standing school bus`)
		assert(worst < 100, `someone waited {worst} s`)
	end)
	T.test("the lights never let both roads go", function()
		for t = 0, Signals.CYCLE * 2, 0.1 do
			local a, b = Signals.state(t, true), Signals.state(t, false)
			assert(a == "Red" or b == "Red", `both open at {t}: {a} {b}`)
		end
	end)
	T.test("a car stops for one parked in its lane", function()
		local flow = Flow.new(County.lanes(), County.load(), 3)
		local start = flow.starts[400]
		local car = Flow.add(
			flow,
			start.lane,
			start.s,
			{ kind = "Sedan", long = 16.5, base = 9.5, paint = 1 }
		)
		assert(car, "no car")
		local p = car.line[math.min(#car.line, car.i + 14)]
		local block = { { position = p, facing = car.facing, v = 0, long = 16 } }
		for k = 1, 400 do
			Flow.step(flow, 0.1, k * 0.1, block)
		end
		local gap = (car.position - p).Magnitude
		assert(car.v == 0 and gap > 17 and gap < 34, `ended {gap} studs away at {car.v}`)
	end)
end
