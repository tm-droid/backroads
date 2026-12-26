--!strict
--[[
One vehicle's machinery: engine, clutch, gears, wheels, brakes, springs and tyres.
It knows nothing about Roblox. The caller says how each wheel meets the road; it answers with
the force at each wheel. Wheels are in the order front left, front right, rear left, rear right.
Forward and right are positive. Real units throughout.
]]
local Specs = require(script.Parent.Specs)
local Tyre = require(script.Parent.Tyre)

type Spec = Specs.Spec
export type Contact = {
	touching: boolean,
	compression: number, -- metres above rest height, negative when drooping
	rate: number, -- m/s, positive when compressing
	forward: number, -- speed of the car over the road at this wheel
	right: number,
	surface: string,
}
export type Force = { forward: number, right: number, up: number }
export type Controls = {
	throttle: number,
	brake: number,
	clutch: number, -- pedal: 1 is pushed down
	handbrake: number,
	steer: number, -- -1 left to 1 right, as an angle share after Steering.luau
	starter: boolean,
	ignition: boolean,
}
export type Assists = { abs: boolean, traction: boolean, autoClutch: boolean, autoGears: boolean }
export type Wheel = {
	spin: number, -- rad/s
	along: number, -- tyre stretch, metres
	across: number,
	load: number,
	slip: number, -- 1 is the grip limit: feeds sound, smoke and skid marks
	turned: number, -- radians, for the visible wheel
}
export type State = {
	engine: number, -- rad/s
	running: boolean,
	gear: number, -- -1 reverse, 0 neutral
	wanted: number,
	shifting: number, -- seconds left in a gear change
	sinceShift: number,
	fourWheel: boolean,
	low: boolean,
	fuel: number,
	heat: number, -- coolant, Celsius
	wheels: { Wheel },
	engineLoad: number, -- 0 to 1, for sound
}
-- 1 is new. drift: how much of the pull to one side is left in, 1 unless the driving help takes some out
export type Condition = {
	engine: number,
	brakes: number,
	tyres: number,
	springs: number?,
	drift: number?,
}

local Car = {}
local RPM = 60 / (2 * math.pi)
local STEPS = 16 -- small steps per frame, for the fast-moving parts
local GRAVITY = 9.81
Car.SHIFT_TIME = 0.36

function Car.new(spec: Spec): State
	local wheels: { Wheel } = {}
	for i = 1, 4 do
		wheels[i] = { spin = 0, along = 0, across = 0, load = 0, slip = 0, turned = 0 }
	end
	return {
		engine = 0,
		running = false,
		gear = 0,
		wanted = 0,
		shifting = 0,
		sinceShift = 10,
		fourWheel = false,
		low = false,
		fuel = spec.tank * 0.6,
		heat = 20,
		wheels = wheels,
		engineLoad = 0,
	}
end

function Car.rpm(state: State): number
	return state.engine * RPM
end

local function curve(points: { { number } }, x: number): number
	if x <= points[1][1] then
		return points[1][2]
	end
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if x <= b[1] then
			return a[2] + (b[2] - a[2]) * (x - a[1]) / (b[1] - a[1])
		end
	end
	return 0
end

-- Engine turns per wheel turn. 0 in neutral.
function Car.ratio(spec: Spec, state: State): number
	local gear = if state.gear == -1 then -spec.reverse else spec.gears[state.gear] or 0
	local low = if state.low then spec.lowRange or 1 else 1
	return gear * spec.final * low
end

-- Ask for a gear. It engages part way through the change.
function Car.shift(spec: Spec, state: State, gear: number)
	gear = math.clamp(gear, -1, #spec.gears)
	if gear ~= state.wanted then
		state.wanted = gear
		state.shifting = Car.SHIFT_TIME
	end
end

-- When a driver would change gear: early when gentle, late with the foot down.
local function chooseGear(spec: Spec, state: State, throttle: number, speed: number)
	if state.gear < 1 or state.shifting > 0 or state.sinceShift < 0.7 then
		return
	end
	local low = if state.low then spec.lowRange or 1 else 1
	local function rpmIn(gear: number): number
		return math.abs(speed) / spec.radius * spec.gears[gear] * spec.final * low * RPM
	end
	local up = spec.idle * 2.5 + (spec.redline * 0.93 - spec.idle * 2.5) * throttle ^ 1.3
	local down = spec.idle * 1.45 + (spec.redline * 0.48 - spec.idle * 1.45) * throttle ^ 2
	local spinning = false
	for _, w in state.wheels do
		spinning = spinning or w.spin * spec.radius > math.abs(speed) * 1.3 + 2
	end
	if state.gear < #spec.gears and rpmIn(state.gear) > up and not spinning then
		Car.shift(spec, state, state.gear + 1)
	elseif state.gear > 1 and rpmIn(state.gear) < down then
		-- Skip gears when braking hard; never land above the shift-up point
		local gear = state.gear - 1
		while gear > 1 and rpmIn(gear) < down do
			gear -= 1
		end
		if rpmIn(gear) < up * 0.95 then
			Car.shift(spec, state, gear)
		end
	end
end

-- Spring, damper, anti-roll bar and bump rubber for all four corners.
-- worn: how much the dampers still do, 1 when new
local function springs(spec: Spec, contacts: { Contact }, worn: number): { number }
	local loads: { number } = {}
	for i, c in contacts do
		local front = i <= 2
		local rest = spec.mass * GRAVITY * (if front then spec.front else 1 - spec.front) / 2
		if c.touching then
			local other = contacts[if i % 2 == 1 then i + 1 else i - 1]
			local k = if front then spec.spring.front else spec.spring.rear
			local damper = if c.rate > 0
				then (if front then spec.bump.front else spec.bump.rear)
				else (if front then spec.rebound.front else spec.rebound.rear)
			damper *= 0.35 + 0.65 * worn
			local bar = if front then spec.antiRoll.front else spec.antiRoll.rear
			local otherAt = if other.touching then other.compression else -spec.travel
			local load = rest
				+ k * c.compression
				+ damper * c.rate
				+ bar * (c.compression - otherAt)
			local past = c.compression - spec.bumpStop
			if past > 0 then
				load += k * 6 * past + damper * 2 * math.max(c.rate, 0)
			end
			loads[i] = math.max(load, 0)
		else
			loads[i] = 0
		end
	end
	return loads
end

-- What a load takes of all that pushes on the car, lengthwise and otherwise. It holds the body back by that much where it
-- sits, and that is all its weight and its inertia do. on: kilos carried by the body; trail: kilos rolling behind it
function Car.share(spec: Spec, on: number, trail: number): (number, number)
	return (on + trail) / (spec.mass + on + trail), on / (spec.mass + on)
end

-- The angle of each front wheel: the inner one turns more.
function Car.wheelAngles(spec: Spec, steer: number): (number, number)
	local angle = steer * spec.maxSteer
	if math.abs(angle) < 1e-4 then
		return angle, angle
	end
	local turn = spec.wheelbase / math.tan(angle)
	return math.atan(spec.wheelbase / (turn + spec.track / 2)),
		math.atan(spec.wheelbase / (turn - spec.track / 2))
end

local function toward(value: number, by: number): number
	return if math.abs(value) <= by then 0 else value - math.sign(value) * by
end

function Car.step(
	spec: Spec,
	state: State,
	controls: Controls,
	assists: Assists,
	weather: Tyre.Weather,
	condition: Condition,
	contacts: { Contact },
	dt: number
): { Force }
	local h = dt / STEPS
	local loads = springs(spec, contacts, condition.springs or 1)
	local left, right = Car.wheelAngles(spec, controls.steer)
	-- Worn bushes and knocked springs let the front wheels point a little to the right, and an old brake grabs on one side
	local bent = math.clamp(((1 - (condition.springs or 1)) - 0.25) / 0.75, 0, 1)
		* (condition.drift or 1)
	left += bent * 0.0035
	right += bent * 0.0035
	local uneven = 0.09 * math.clamp((0.6 - condition.brakes) / 0.6, 0, 1) * (condition.drift or 1)
	local speed = 0
	for _, c in contacts do
		speed += c.forward / 4
	end

	-- Gears
	state.sinceShift += dt
	if assists.autoGears then
		chooseGear(spec, state, controls.throttle, speed)
	end
	if state.shifting > 0 then
		state.shifting -= dt
		if state.shifting <= Car.SHIFT_TIME / 2 and state.gear ~= state.wanted then
			state.gear = state.wanted
		end
		if state.shifting <= 0 then
			state.shifting, state.sinceShift = 0, 0
		end
	end
	local ratio = Car.ratio(spec, state)

	-- Clutch: how much of its grip is in use
	local grip = (1 - math.clamp(controls.clutch, 0, 1)) ^ 1.5
	local throttle = math.clamp(controls.throttle, 0, 1)
	if state.shifting > 0 and (assists.autoClutch or assists.autoGears) then
		grip, throttle = 0, throttle * 0.15
	elseif assists.autoClutch then
		-- Slips like a careful foot when pulling away, and creeps a little at idle
		local rpm = state.engine * RPM
		local bite = math.clamp((rpm - spec.idle * 1.02) / (spec.idle * 1.3), 0, 1)
		local creep = if controls.brake > 0.05 or controls.handbrake > 0.3 then 0 else 0.07
		local locked = math.abs(speed / spec.radius * ratio) * RPM > spec.idle * 1.05
		grip = if locked then 1 else math.max(bite, creep)
	end

	-- Road under each wheel, in the wheel's own directions
	local along: { number }, across: { number } = {}, {}
	local peak: { number }, stretch: { number }, shape: { number }, roll: { number } =
		{}, {}, {}, {}
	local cosA: { number }, sinA: { number } = {}, {}
	for i, c in contacts do
		local angle = if i == 1 then left elseif i == 2 then right else 0
		cosA[i], sinA[i] = math.cos(angle), math.sin(angle)
		along[i] = c.forward * cosA[i] + c.right * sinA[i]
		across[i] = c.right * cosA[i] - c.forward * sinA[i]
		local mu, s, sh, r = Tyre.ground(c.surface, weather)
		local rest = spec.mass * GRAVITY / 4
		mu *= 1 - 0.07 * math.clamp(loads[i] / rest - 1, -1, 2) -- a heavily loaded tyre grips a little less per kilo
		mu *= spec.grip
		peak[i], stretch[i], shape[i], roll[i] = mu * (0.72 + 0.28 * condition.tyres), s, sh, r
	end

	local driven: { number } = if state.fourWheel and spec.canFourWheel
		then { 1, 2, 3, 4 }
		elseif spec.drive == "front" then { 1, 2 }
		else { 3, 4 }
	local isDriven = { false, false, false, false }
	for _, i in driven do
		isDriven[i] = true
	end
	local driveInertia = spec.wheelInertia * #driven

	-- Traction control eases off when a driven wheel spins up. One hanging in the air doesn't count: the brakes hold that
	if assists.traction then
		local worst = 0
		for _, i in driven do
			if loads[i] < spec.mass * GRAVITY * 0.04 then
				continue
			end
			worst = math.max(
				worst,
				state.wheels[i].along / Tyre.STRETCH_LENGTH / (Tyre.PEAK_SPIN * stretch[i])
			)
		end
		throttle *= math.clamp(1.9 - worst, 0.08, 1)
	end

	-- Engine on, off, starting
	local canRun = controls.ignition and state.fuel > 0
	if not canRun then
		state.running = false
	end
	local power = 0
	local fx, fy = { 0, 0, 0, 0 }, { 0, 0, 0, 0 }
	for _ = 1, STEPS do
		local rpm = state.engine * RPM
		if state.running and rpm < spec.idle * 0.45 then
			state.running = false -- stalled
		elseif not state.running and canRun and rpm > spec.idle * 0.62 then
			state.running = true -- caught, on the starter or from a push
		end
		local torque = -(spec.engineDrag[1] + spec.engineDrag[2] * rpm / 1000)
		if state.running then
			local cold = 1 + 0.35 * math.clamp((60 - state.heat) / 60, 0, 1) -- a cold engine idles faster
			local hold = math.clamp((spec.idle * cold - rpm) / 260 + 0.12, 0, 0.55)
			-- A little pedal gives a lot of pull at low revs, as a real throttle does
			local pedal = throttle ^ (0.5 + 0.5 * math.min(rpm / spec.redline, 1))
			local open = if rpm > spec.redline then 0 else math.max(pedal, hold)
			local made = curve(spec.torque, rpm) * open * (0.6 + 0.4 * condition.engine)
			torque += made
			power += math.max(made, 0) * state.engine / STEPS
		elseif controls.starter and controls.ignition then
			-- A bigger engine has a bigger starter
			torque += 6.8 * spec.engineDrag[1] * math.clamp(1 - rpm / (spec.idle * 0.85), 0, 1)
		end
		state.engine = math.max(0, state.engine + torque / spec.engineInertia * h)

		-- Clutch: pulls engine and wheels to the same speed, up to what it can hold
		if ratio ~= 0 and grip > 0 then
			local mean = 0
			for _, i in driven do
				mean += state.wheels[i].spin / #driven
			end
			local reflected = driveInertia / (ratio * ratio)
			local impulse = (state.engine - mean * ratio)
				* spec.engineInertia
				* reflected
				/ (spec.engineInertia + reflected)
			-- An automatic clutch lets go before the engine is dragged below idle
			local free = if assists.autoClutch and state.running
				then math.clamp((state.engine * RPM / spec.idle - 0.6) / 0.25, 0, 1)
				else 1
			local most = spec.clutch * grip * h * (if impulse > 0 then free else 1)
			impulse = math.clamp(impulse, -most, most)
			state.engine = math.max(0, state.engine - impulse / spec.engineInertia)
			local loss = if impulse > 0 then 0.92 else 1
			for _, i in driven do
				state.wheels[i].spin += impulse * ratio * loss / #driven / spec.wheelInertia
			end
		end

		-- At low speed it also brakes a wheel that spins alone, which sends the push to the other side of the axle
		if assists.traction and math.abs(speed) < 9 then
			for i = 1, 3, 2 do
				local a, b = state.wheels[i], state.wheels[i + 1]
				if isDriven[i] and math.max(a.slip, b.slip) > 1.3 then
					local share2 = (a.spin - b.spin) / 2 * spec.wheelInertia
					local most = 1500 * h
					share2 = math.clamp(share2, -most, most)
					a.spin -= share2 / spec.wheelInertia
					b.spin += share2 / spec.wheelInertia
				end
			end
		end

		for i, w in state.wheels do
			local vx, vy = along[i], across[i]
			local fast = math.clamp(math.abs(vx) / 4, 0, 1)
			local slideX, slideY = w.spin * spec.radius - vx, -vy
			local length = Tyre.STRETCH_LENGTH
			-- The tyre winds up like a spring, then lets go at a rate set by how fast it rolls
			local dx, dy =
				slideX - math.abs(vx) * w.along / length, slideY - math.abs(vx) * w.across / length
			local limitX = Tyre.PEAK_SPIN * stretch[i] * length * (1 + 9 * fast)
			local limitY = Tyre.PEAK_ANGLE * stretch[i] * length * (1 + 6 * fast)
			w.along = math.clamp(w.along + dx * h, -limitX, limitX)
			w.across = math.clamp(w.across + dy * h, -limitY, limitY)
			local settle = 0.06 * (1 - fast) -- stops the car rocking for ever after it halts
			local a = (w.along + settle * slideX) / length / (Tyre.PEAK_SPIN * stretch[i])
			local b = (w.across + settle * slideY) / length / (Tyre.PEAK_ANGLE * stretch[i])
			local px, py = Tyre.push(a, b, loads[i], peak[i], shape[i])
			w.slip = math.sqrt(a * a + b * b)
			fx[i] += px / STEPS
			fy[i] += py / STEPS

			-- Brakes can only ever stop the wheel, not turn it back
			local share = if i <= 2 then spec.brakeFront / 2 else (1 - spec.brakeFront) / 2
			local brake = controls.brake * spec.brake * share * (0.55 + 0.45 * condition.brakes)
			brake *= if i % 2 == 0 then 1 + uneven else 1 - uneven
			if assists.abs and math.abs(speed) > 2 and a * math.sign(vx) < -1 then
				brake *= math.clamp(2.2 + a * math.sign(vx), 0.1, 1)
			end
			if i > 2 then
				brake += controls.handbrake * spec.handbrake / 2
			end
			w.spin -= px * spec.radius / spec.wheelInertia * h
			w.spin =
				toward(w.spin, (brake + roll[i] * loads[i] * spec.radius) / spec.wheelInertia * h)
		end
	end

	-- Fuel and heat
	state.engineLoad = if state.running then math.max(throttle, 0.1) else 0
	if state.running then
		local grams = (power / 3.6e6 * spec.thirst + 0.00016) * dt
		if power > 0 then
			state.fuel = math.max(0, state.fuel - grams / 745)
		end
		state.heat += ((if state.heat > 88 then 88 - state.heat else 0.35) + power / 120000) * dt
	else
		state.heat += (20 - state.heat) * dt / 1500
	end

	local out: { Force } = {}
	for i, w in state.wheels do
		w.load = loads[i]
		w.turned = (w.turned + w.spin * dt) % (2 * math.pi)
		out[i] = {
			forward = fx[i] * cosA[i] - fy[i] * sinA[i],
			right = fy[i] * cosA[i] + fx[i] * sinA[i],
			up = loads[i],
		}
	end
	return out
end

-- Air resistance, against the direction of travel.
function Car.drag(spec: Spec, speed: number): number
	return -0.5 * 1.2 * spec.drag * speed * math.abs(speed)
end

return Car
