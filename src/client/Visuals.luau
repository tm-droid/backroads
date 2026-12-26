--!strict
-- Dresses every car in its model and moves the parts: wheels, needles, doors, wipers, lamps.
local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Cabin = require(Shared.Drive.Cabin)
local Chassis = require(Shared.Drive.Chassis)
local Look = require(Shared.Look)
local Models = require(Shared.Models)
local Net = require(Shared.Net)
local Rig = require(Shared.Drive.Rig)
local Sky = require(Shared.Sky)
local Specs = require(Shared.Drive.Specs)

local Odometer = require(script.Parent.Odometer)
local Shade = require(script.Parent.Shade)

local Visuals = {}

export type Feed = {
	steer: number, -- share of full lock
	rpm: number,
	speed: number, -- m/s
	throttle: number,
	brake: number,
	clutch: number,
	gear: number,
	handbrake: number,
	fuel: number,
	heat: number,
	running: boolean,
	drop: { number }, -- studs
	spin: { number }, -- radians
}
-- A part that moves. Turning or sliding by a plus amount does what its name says: a door opens, a wheel
-- rolls forward, a needle climbs, the steering wheel steers right. The model's maker sets the axis so.
type Mover = {
	welds: { { weld: Weld, rest: CFrame } },
	pivot: Vector3,
	axis: Vector3,
	sweep: number?, -- degrees from one end to the other
	top: number?, -- what a dial reads at the end of its sweep
	open: number?, -- degrees when open
	travel: number?, -- studs, for parts that slide
	parent: string?, -- the part it rides on
	own: CFrame, -- its own movement
	at: CFrame?, -- where that and its parent put it
}
export type Car = {
	model: Model,
	root: BasePart,
	kind: string,
	chassis: Chassis.Class, -- for finding the ground; only drives when it is ours
	cabin: Cabin.State,
	origin: CFrame,
	movers: { [string]: Mover },
	order: { Mover }, -- parents before the parts that ride on them
	lamps: { [string]: { BasePart } },
	lit: { [string]: boolean },
	lights: { [string]: { Light } },
	paint: { BasePart },
	feed: Feed,
	filled: number, -- how many times the tank has been filled
	live: boolean, -- the feed comes from our own physics
	smooth: { [string]: number },
	ready: boolean,
	shade: BasePart?, -- the dark under it
	counter: Odometer.Counter?,
	gripAt: Attachment?,
}
local cars: { [Model]: Car } = {}
Visuals.cars = cars
Visuals.fetched = {} :: { [string]: number } -- seconds each kind of car took to fetch

local WHEELS = { "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR" }
local CALIPERS = { "Caliper_FL", "Caliper_FR", "Caliper_RL", "Caliper_RR" }
local DUST = Color3.fromRGB(128, 112, 88)
local DOORS = { "Door_FL", "Door_FR", "Door_RL", "Door_RR" }
local PLATES = { "DrumPlate_FL", "DrumPlate_FR", "DrumPlate_RL", "DrumPlate_RR" }
local AXLES = { "AxleFront", "AxleRear" }
local CRANKS = { "WindowCrank_FL", "WindowCrank_FR", "WindowCrank_RL", "WindowCrank_RR" }
local LIDS = {
	"Boot",
	"Tailgate",
	"TailgateStay_L",
	"TailgateStay_R",
	"TailgateStayLow_L",
	"TailgateStayLow_R",
	"ParcelShelf",
	"ShelfCord_L",
	"ShelfCord_R",
	"Door_BL",
	"Door_BR",
}
local WINDOWS = { "Window_FL", "Window_FR", "Window_RL", "Window_RR" }

local function light(class: string, parent: Instance, props: { [string]: any }): Light
	local l = Instance.new(class) :: any
	for k, v in props do
		l[k] = v
	end
	l.Enabled = false
	l.Parent = parent
	return l
end

local function addLights(car: Car)
	local spec = Specs[car.kind]
	local function spot(x: number, y: number, z: number, look: CFrame): Attachment
		local a = Instance.new("Attachment")
		a.CFrame = car.origin * CFrame.new(Rig.point(Vector3.new(x, y, z))) * look
		a.Parent = car.root
		return a
	end
	local nose, tail = spec.wheelbase / 2 + 0.95, -spec.wheelbase / 2 - 1.12
	local wide, high = spec.track * 0.38, spec.height + 0.10
	car.lights = {
		head = {},
		high = {},
		brake = {},
		tail = {},
		reverse = {},
		left = {},
		right = {},
		dome = {},
		dash = {},
	}
	for _, side in { -1, 1 } do
		local front = spot(side * wide, nose, high, CFrame.Angles(math.rad(-2.6), 0, 0))
		-- A lamp reaches 120 studs at most (34 m), so a second pair further ahead carries the beam on
		local ahead =
			spot(side * wide * 0.8, nose + 22, high + 0.8, CFrame.Angles(math.rad(-1.6), 0, 0))
		local warm = Color3.fromRGB(255, 226, 180)
		local near = {
			Range = 120,
			Angle = 70,
			Brightness = 5,
			Color = warm,
			Shadows = side == -1,
			Face = Enum.NormalId.Front,
		}
		local far =
			{ Range = 90, Angle = 46, Brightness = 1.6, Color = warm, Face = Enum.NormalId.Front }
		local full = {
			Range = 120,
			Angle = 38,
			Brightness = 9,
			Color = Color3.fromRGB(255, 238, 208),
			Face = Enum.NormalId.Front,
		}
		table.insert(car.lights.head, light("SpotLight", front, near))
		table.insert(car.lights.head, light("SpotLight", ahead, far))
		table.insert(car.lights.high, light("SpotLight", ahead, full))
		local back = spot(side * wide, tail, high + 0.1, CFrame.Angles(0, math.pi, 0))
		table.insert(
			car.lights.tail,
			light(
				"SpotLight",
				back,
				{ Range = 7, Angle = 130, Brightness = 0.22, Color = Color3.fromRGB(255, 40, 30) }
			)
		)
		table.insert(
			car.lights.brake,
			light(
				"SpotLight",
				back,
				{ Range = 18, Angle = 130, Brightness = 2.4, Color = Color3.fromRGB(255, 36, 26) }
			)
		)
		table.insert(
			car.lights.reverse,
			light(
				"SpotLight",
				back,
				{ Range = 20, Angle = 110, Brightness = 1.4, Color = Color3.fromRGB(255, 246, 228) }
			)
		)
		local name = if side == -1 then "left" else "right"
		table.insert(
			car.lights[name],
			light(
				"PointLight",
				front,
				{ Range = 7, Brightness = 0.3, Color = Color3.fromRGB(255, 128, 20) } -- 21 W: a glow at night, nothing by day
			)
		)
		table.insert(
			car.lights[name],
			light(
				"PointLight",
				back,
				{ Range = 7, Brightness = 0.3, Color = Color3.fromRGB(255, 128, 20) } -- 21 W: a glow at night, nothing by day
			)
		)
	end
	local layout = Rig.Layouts[car.kind]
	table.insert(
		car.lights.dome,
		light(
			"PointLight",
			spot(0, layout.eye.Y - 0.1, layout.eye.Z + 0.12, CFrame.identity),
			{ Range = 6, Brightness = 0.16, Color = Color3.fromRGB(255, 214, 160) } -- a 5 W bulb
		)
	)
	local g = layout.grip.at
	table.insert(
		car.lights.dash,
		light(
			"PointLight",
			spot(g.X, g.Y + 0.10, g.Z + 0.06, CFrame.identity),
			{ Range = 1.7, Brightness = 0.10, Color = Color3.fromRGB(170, 226, 150) }
		)
	)
end

local function dress(car: Car)
	local template = Models.get(car.kind)
	if not template or not car.model.Parent then
		for _, part in car.model:GetChildren() do
			if part.Name == "Hull" then
				(part :: BasePart).LocalTransparencyModifier = 0
			end
		end
		return
	end
	local skin = template:Clone()
	skin.Name = "Skin"
	for _, part in skin:GetDescendants() do
		if part:IsA("BasePart") then
			local rest = part.CFrame
			local move = if part:GetAttribute("Pivot") then part:GetAttribute("Move") else "Fixed"
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1, weld.C0 = car.root, part, car.origin * rest
			weld.Parent = part
			part.Anchored, part.Massless, part.CanCollide, part.CanQuery, part.CanTouch =
				false, true, false, false, false
			part:SetAttribute("Rest", part.Color)
			part:SetAttribute("Clear", part.Transparency)
			if move ~= "Fixed" then
				local mover = car.movers[move]
				if not mover then
					mover = {
						welds = {},
						pivot = part:GetAttribute("Pivot"),
						axis = (part:GetAttribute("Axis") or Vector3.xAxis).Unit,
						sweep = part:GetAttribute("Sweep"),
						top = part:GetAttribute("Top"),
						open = part:GetAttribute("Open"),
						travel = part:GetAttribute("Travel"),
						parent = part:GetAttribute("Parent"),
						own = CFrame.identity,
					}
					car.movers[move] = mover
				end
				table.insert(mover.welds, { weld = weld, rest = rest })
			end
			if Look[part.Name] and Look[part.Name].glow then
				local name = part:GetAttribute("Lamp") or part.Name
				car.lamps[name] = car.lamps[name] or {}
				table.insert(car.lamps[name], part)
			elseif part.Name == "Paint" then
				table.insert(car.paint, part)
			end
		end
	end
	local function depth(m: Mover): number
		local up = m.parent and car.movers[m.parent]
		return if up then 1 + depth(up) else 0
	end
	for _, m in car.movers do
		table.insert(car.order, m)
	end
	table.sort(car.order, function(x, y)
		return depth(x) < depth(y)
	end)
	skin.Parent = car.model
	-- Paint, and the dust and mud on it: thickest low down, and never glossy
	local lower: { [BasePart]: Color3 } = {}
	for _, p in skin:GetDescendants() do
		if p:IsA("BasePart") and (p.Name == "PaintLower" or p.Name == "PaintDark") then
			lower[p] = p.Color
		end
	end
	local function colour()
		local c = car.model:GetAttribute("Colour")
		local dirt = car.model:GetAttribute("Dirt") or 0
		Models.soil(skin, dirt)
		if typeof(c) == "Color3" then
			for _, p in car.paint do
				p.Color = c:Lerp(DUST, 0.12 * dirt)
				p.Reflectance = Look.Paint.shine * (1 - 0.9 * dirt)
			end
		end
		for p, clean in lower do
			p.Color = clean:Lerp(DUST, 0.12 * dirt)
		end
	end
	colour()
	car.model:GetAttributeChangedSignal("Colour"):Connect(colour)
	car.model:GetAttributeChangedSignal("Dirt"):Connect(colour)
	local dialled = car.movers.SpeedoNeedle
	if dialled then
		car.counter =
			Odometer.new(car.kind, dialled.pivot, dialled.axis, car.root, car.origin, car.model)
	end
	car.ready = true
	car.shade = Shade.new(car.kind, car.model)
end

-- Say how a named part has moved; settle() puts them all in place.
local function place(car: Car, name: string, change: CFrame)
	local mover = car.movers[name]
	if mover then
		mover.own = change
	end
end
local function settle(car: Car)
	for _, m in car.order do
		local up = m.parent and car.movers[m.parent]
		local at = if up then (up.at or CFrame.identity) * m.own else m.own
		if not (m.at and m.at:FuzzyEq(at, 1e-4)) then
			m.at = at
			local whole = car.origin * at
			for _, w in m.welds do
				w.weld.C0 = whole * w.rest
			end
		end
	end
end
local function about(mover: Mover, angle: number): CFrame
	return CFrame.new(mover.pivot)
		* CFrame.fromAxisAngle(mover.axis, angle)
		* CFrame.new(-mover.pivot)
end
local function turn(car: Car, name: string, angle: number)
	local mover = car.movers[name]
	if mover then
		mover.own = about(mover, angle)
	end
end
-- share: 0 shut or at rest, 1 fully open, pulled or at the end of its sweep
local function open(car: Car, name: string, share: number)
	local mover = car.movers[name]
	if not mover then
		return
	end
	if mover.travel and string.sub(name, 1, 5) == "Door_" then
		-- A van's side door steps out of its hole first, then runs back along the body
		local out = math.min(share / 0.16, 1)
		local back = math.max(0, share - 0.07) / 0.93
		mover.own = CFrame.new(
			math.sign(mover.pivot.X) * 0.12 / Rig.STUD * out * out * (3 - 2 * out),
			0,
			math.abs(mover.axis.Z * mover.travel) * back
		)
	elseif mover.travel then
		mover.own = CFrame.new(mover.axis * mover.travel * share)
	else
		mover.own = about(mover, math.rad(mover.open or mover.sweep or 0) * share)
	end
end
local function dial(car: Car, name: string, value: number)
	local mover = car.movers[name]
	if mover then
		open(car, name, math.clamp(value / (mover.top or 1), 0, 1.03))
	end
end

local function ease(car: Car, name: string, goal: number, rate: number, dt: number): number
	local now = car.smooth[name] or goal
	now += (goal - now) * (1 - math.exp(-rate * dt))
	car.smooth[name] = now
	return now
end

local function setLamp(car: Car, name: string, on: boolean)
	if car.lit[name] == on then
		return
	end
	car.lit[name] = on
	for _, part in car.lamps[name] or {} do
		local look = Look[part.Name]
		local rest = part:GetAttribute("Rest")
		local amber = name == "LampPark" and rest and rest.R - rest.B > 0.4 -- coloured glass, not clear
		part.Material = if on
			then Enum.Material.Neon
			else look.material or Enum.Material.SmoothPlastic
		part.Color = if on
			then (if amber then Color3.fromRGB(255, 148, 42) else look.glow or look.colour)
			else rest or look.colour
		local clear = part:GetAttribute("Clear") or 0
		part.Transparency = if on then math.min(clear, 0.15) else clear
	end
end
local function setLights(car: Car, name: string, on: boolean)
	for _, l in car.lights[name] do
		if l.Enabled ~= on then
			l.Enabled = on
		end
	end
end

local function readFeed(car: Car, dt: number)
	local m, f = car.model, car.feed
	local spec = Specs[car.kind]
	local base = car.root.CFrame * car.origin
	f.speed = car.root.AssemblyLinearVelocity:Dot(base.LookVector) * Rig.STUD
	f.steer = ease(car, "steer", m:GetAttribute("Steer") or 0, 14, dt)
	f.rpm = ease(car, "rpm", m:GetAttribute("Rpm") or 0, 14, dt)
	f.throttle, f.brake = m:GetAttribute("Throttle") or 0, m:GetAttribute("Brake") or 0
	f.gear, f.handbrake = m:GetAttribute("Gear") or 0, m:GetAttribute("Handbrake") or 1
	f.fuel, f.running = m:GetAttribute("Fuel") or 0, f.rpm > 300
	f.heat = 88
	for i = 1, 4 do
		local rise = car.chassis:feel(base, i)
		f.drop[i] = ease(car, "drop" .. i, if rise then -rise else spec.travel / Rig.STUD, 30, dt)
		f.spin[i] = (f.spin[i] + f.speed / spec.radius * dt) % (2 * math.pi)
	end
end

local function move(car: Car, dt: number)
	local spec, f, s = Specs[car.kind], car.feed, car.cabin
	local signal = s.indicator
	Cabin.step(s, f.steer, dt)
	if car.live and signal ~= 0 and s.indicator == 0 then
		Net.Cabin:FireServer({ kind = "indicator", value = 0 }) -- or the server would switch it on again later
	end
	local left, right = 0, 0
	if math.abs(f.steer) > 1e-3 then
		local bend = spec.wheelbase / math.tan(f.steer * spec.maxSteer)
		left, right =
			math.atan(spec.wheelbase / (bend + spec.track / 2)),
			math.atan(spec.wheelbase / (bend - spec.track / 2))
	end
	for i = 1, 4 do
		local name = WHEELS[i]
		local wheel = car.movers[name]
		if wheel then
			local hub = wheel.pivot
			local lean = if i == 1 then left elseif i == 2 then right else 0
			local seat = CFrame.new(hub - Vector3.yAxis * f.drop[i]) * CFrame.Angles(0, -lean, 0)
			place(car, name, seat * CFrame.fromAxisAngle(wheel.axis, f.spin[i]) * CFrame.new(-hub))
			place(car, CALIPERS[i], seat * CFrame.new(-hub))
			place(car, PLATES[i], seat * CFrame.new(-hub))
		end
	end
	-- A solid axle rises and tilts with its two wheels
	for i, name in AXLES do
		local axle = car.movers[name]
		if axle then
			local l, r = f.drop[i * 2 - 1], f.drop[i * 2]
			local tilt = math.atan((l - r) * Rig.STUD / spec.track)
			place(
				car,
				name,
				CFrame.new(axle.pivot - Vector3.yAxis * (l + r) / 2)
					* CFrame.Angles(0, 0, tilt)
					* CFrame.new(-axle.pivot)
			)
		end
	end
	turn(car, "DriveshaftRear", f.spin[3] * 3)
	turn(car, "DriveshaftFront", f.spin[1] * 3)
	turn(car, "SteeringWheel", f.steer * spec.maxSteer * spec.steerRatio)
	local power = s.key > 0
	local mph = math.abs(f.speed) * 2.237
	local full = f.fuel / spec.tank
	local warm = math.clamp((f.heat - 40) / 100, 0, 1)
	dial(car, "SpeedoNeedle", ease(car, "mph", if power then mph else 0, 9, dt))
	dial(car, "TachoNeedle", ease(car, "tacho", if power then f.rpm / 1000 else 0, 18, dt))
	dial(car, "FuelNeedle", ease(car, "fuel", if power then full else 0, 1.2, dt))
	dial(car, "TempNeedle", ease(car, "heat", if power then warm else 0, 1, dt))
	-- Oil pressure climbs with engine speed and falls as the oil warms; the battery is charged above idle
	local oil = if f.running then math.clamp(18 + f.rpm / 70 - 14 * warm, 0, 58) else 0
	dial(car, "OilNeedle", ease(car, "oil", oil, 2.5, dt))
	local volts = if not power
		then 0
		elseif f.running then 5.4 + math.min(f.rpm / 3000, 1) * 0.7
		else 4.1
	dial(car, "VoltsNeedle", ease(car, "volts", volts, 4, dt))
	turn(car, "Handbrake", math.rad(ease(car, "handbrake", f.handbrake, 12, dt) * 24))
	turn(car, "PedalGas", math.rad(ease(car, "gas", f.throttle, 20, dt) * 16))
	turn(car, "PedalBrake", math.rad(ease(car, "brake", f.brake, 20, dt) * 12))
	turn(car, "PedalClutch", math.rad(ease(car, "clutch", f.clutch, 20, dt) * 20))
	turn(car, "StalkLights", math.rad(ease(car, "stalkL", s.indicator, 18, dt) * 9))
	turn(car, "StalkWipers", math.rad(ease(car, "stalkW", s.wipers, 18, dt) * 5))
	open(car, "Ignition", ease(car, "key", s.key / 3, 16, dt))
	open(car, "Hazard", ease(car, "hazard", if s.hazard then 1 else 0, 25, dt))
	turn(car, "RadioVolume", math.rad(ease(car, "volume", s.volume, 12, dt) * 270))
	turn(car, "RadioTuner", math.rad(ease(car, "station", s.radio, 8, dt) * 40))
	turn(car, "LightSwitch", math.rad(ease(car, "lights", s.lights, 16, dt) * 35))
	local lever = car.movers.GearLever
	if lever then
		-- An H gate: odd gears forward, even gears back
		local g = f.gear
		local across = if g == -1 then 1 elseif g == 0 then 0 else math.floor((g - 1) / 2) - 1
		local along = if g == 0 then 0 elseif g == -1 or g % 2 == 0 then 1 else -1
		local a, b = ease(car, "leverX", across, 16, dt), ease(car, "leverY", along, 16, dt)
		place(
			car,
			"GearLever",
			CFrame.new(lever.pivot)
				* CFrame.Angles(math.rad(b * 9), 0, math.rad(-a * 7))
				* CFrame.new(-lever.pivot)
		)
	end
	for i = 1, 4 do
		open(car, DOORS[i], ease(car, DOORS[i], if s.doors[i] then 1 else 0, 5, dt))
		local window = ease(car, WINDOWS[i], s.windows[i], 1.6, dt)
		open(car, WINDOWS[i], window)
		turn(car, CRANKS[i], window * 6 * math.pi)
	end
	open(car, "Bonnet", ease(car, "bonnet", if s.bonnet then 1 else 0, 4, dt))
	local boot = ease(car, "boot", if s.boot then 1 else 0, 4, dt)
	for _, name in LIDS do
		open(car, name, boot)
	end
	turn(car, "Glovebox", math.rad(ease(car, "glovebox", if s.glovebox then 70 else 0, 7, dt)))
	-- Heater: the pickup's levers slide and its fan knob turns, the hatchback's are named otherwise
	local fan, temp = ease(car, "fan", s.fan / 4, 14, dt), ease(car, "temp", s.temp / 4, 14, dt)
	local mode = ease(car, "mode", s.mode / 2, 14, dt)
	open(car, "HeaterFan", fan)
	turn(car, "FanKnob", math.rad(-120 * fan))
	open(car, "HeaterTemp", temp)
	open(car, "HeatTemp", temp)
	open(car, "HeaterMode", mode)
	open(car, "HeatMode", mode)
	open(car, "RearSlider", ease(car, "rear", if s.rear then 0.45 else 0, 4, dt))
	local mine = math.rad(ease(car, "visor1", if s.visors[1] then 95 else 0, 7, dt))
	turn(car, "Visor_L", mine)
	turn(car, "Visor_R", math.rad(ease(car, "visor2", if s.visors[2] then 95 else 0, 7, dt)))
	local four = car.live and car.chassis.state.fourWheel
	turn(car, "TransferLever", math.rad(ease(car, "transfer", if four then -13 else 0, 9, dt)))
	local wipe = Cabin.wiper(s)
	open(car, "Wiper_L", wipe)
	open(car, "Wiper_R", wipe)
	settle(car)

	local on = Cabin.lamps(s, f.brake > 0.05 and s.key == 2, f.gear)
	setLamp(car, "LampHead", on.head)
	setLamp(car, "LampHigh", on.high)
	setLamp(car, "LampPark", on.park)
	setLamp(car, "LampTail", on.park)
	setLamp(car, "LampPlate", on.park)
	setLamp(car, "LampIndL", on.left)
	setLamp(car, "LampIndR", on.right)
	setLamp(car, "LampBrake", on.brake)
	setLamp(car, "LampReverse", on.reverse)
	setLamp(car, "LampDash", on.dash)
	setLamp(car, "DialWhite", on.dash)
	setLamp(car, "Needle", on.dash)
	setLamp(car, "Lcd", power and s.radio > 0)
	setLamp(car, "RadioDial", power and (s.radio > 0 or on.dash))
	setLamp(car, "LampBlue", on.high)
	setLamp(car, "LampDome", on.dome)
	setLamp(car, "LampGreen", on.left or on.right)
	setLamp(car, "LampRed", power and (f.handbrake > 0.5 or not f.running))
	setLamp(car, "LampDashLeft", on.left)
	setLamp(car, "LampDashRight", on.right)
	setLamp(car, "LampDashBeam", on.high)
	setLamp(car, "LampDashBrake", power and f.handbrake > 0.1)
	setLamp(car, "LampDashCharge", power and not f.running)
	setLamp(car, "LampDashOil", power and not f.running)
	setLights(car, "head", on.head)
	setLights(car, "high", on.high)
	setLights(car, "tail", on.park)
	setLights(car, "brake", on.brake)
	setLights(car, "reverse", on.reverse)
	setLights(car, "left", on.left)
	setLights(car, "right", on.right)
	setLights(car, "dome", on.dome)
	setLights(car, "dash", on.dash)
	if car.counter then
		local km = car.model:GetAttribute("Km") or 214000
		Odometer.step(car.counter, km, math.abs(f.speed) * dt, on.dash)
	end
	-- The dials only light the cabin once it is dark enough to see it
	local dark = Sky.dark(workspace:GetAttribute("Clock") or 12, Sky.CLEAR)
	for _, lamp in car.lights.dash do
		lamp.Brightness = 0.05 + 0.55 * dark
	end
end

local function add(model: Instance)
	if not model:IsA("Model") or cars[model] then
		return
	end
	local root = model:WaitForChild("Root", 10) :: BasePart?
	if not root then
		return
	end
	local kind = model:GetAttribute("Kind") :: string
	local car: Car = {
		model = model,
		root = root,
		kind = kind,
		chassis = Chassis.new(kind, root, { model }),
		cabin = Cabin.new(),
		origin = Rig.centre(Specs[kind]):Inverse(),
		movers = {},
		order = {},
		lamps = {},
		lit = {},
		lights = {},
		paint = {},
		feed = {
			steer = 0,
			rpm = 0,
			speed = 0,
			throttle = 0,
			brake = 0,
			clutch = 0,
			gear = 0,
			handbrake = 1,
			fuel = 0,
			heat = 20,
			running = false,
			drop = { 0, 0, 0, 0 },
			spin = { 0, 0, 0, 0 },
		},
		live = false,
		filled = 0,
		smooth = {},
		ready = false,
	}
	addLights(car)
	local function readCabin()
		local text = model:GetAttribute("Cabin")
		if type(text) == "string" then
			local new = HttpService:JSONDecode(text)
			local old = car.cabin
			-- Keep the blinkers and wipers in step instead of jumping back to the server's clock
			new.blink = if new.indicator == old.indicator and new.hazard == old.hazard
				then old.blink
				else 0
			new.sweep = if new.wipers == old.wipers or new.wipers == 0 then old.sweep else 0
			new.armed = old.armed and new.indicator == old.indicator
			car.cabin = new
		end
	end
	readCabin()
	model:GetAttributeChangedSignal("Cabin"):Connect(readCabin)
	cars[model] = car
	dress(car)
end

-- Have the shapes of every car you could sit in ready before you do. A mesh made while the game runs is fetched only
-- once the engine has to draw it (PreloadAsync does nothing for those), and a new car stood there in pieces for ten
-- seconds. So your own kind is drawn full size behind the loading cover, and the others as specks too far off to see.
-- They stay in the world afterwards, out of sight, so that nothing is thrown away. Uploaded meshes can just be asked for.
local FULL, SPECK = 9, 40 -- seconds
local function shapes(kind: string, small: boolean): ({ BasePart }, { CFrame })
	local parts, rests = {}, {}
	local template = Models.get(kind)
	local folder = Instance.new("Folder")
	folder.Name = "Fetched" .. kind
	for _, p in if template then template:GetDescendants() else {} do
		if p:IsA("MeshPart") then
			local copy = p:Clone()
			copy:ClearAllChildren()
			for name in copy:GetAttributes() do
				copy:SetAttribute(name, nil) -- or it would be given its surface
			end
			for _, tag in copy:GetTags() do
				copy:RemoveTag(tag)
			end
			copy.Name, copy.Material, copy.Transparency = "Shape", Enum.Material.SmoothPlastic, 0
			copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch, copy.CastShadow =
				true, false, false, false, false
			if small then
				copy.Size *= 0.05 / math.max(copy.Size.X, copy.Size.Y, copy.Size.Z)
			end
			table.insert(rests, if small then CFrame.identity else p.CFrame)
			table.insert(parts, copy)
			copy.Parent = folder
		end
	end
	folder.Parent = workspace.CurrentCamera
	return parts, rests
end
local function hover(parts: { BasePart }, rests: { CFrame }, ahead: number, seconds: number)
	local began, places = os.clock(), table.create(#parts, CFrame.identity)
	while os.clock() - began < seconds do
		local at = workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -ahead)
		for i, rest in rests do
			places[i] = at * rest
		end
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		RunService.RenderStepped:Wait()
	end
	for i, part in parts do
		part.Size *= 0.05 / math.max(part.Size.X, part.Size.Y, part.Size.Z)
		places[i] = CFrame.new(0, 5000, 0)
	end
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
end
local function own(): string?
	for _, car in cars do
		if car.model:GetAttribute("Owner") == Players.LocalPlayer.UserId then
			return car.kind
		end
	end
	return nil
end
function Visuals.fetch()
	local began = os.clock()
	while not own() and os.clock() - began < 60 do
		task.wait(0.1)
	end
	local first = own() or "Hatchback"
	local others = {}
	for kind in Rig.Layouts do
		if kind ~= first then
			table.insert(others, kind)
		end
	end
	if Models.uploaded then
		for _, kind in { first, table.unpack(others) } do
			local template = Models.get(kind)
			pcall(function()
				ContentProvider:PreloadAsync({ template :: any })
			end)
			Visuals.fetched[kind] = os.clock() - began
		end
		return
	end
	local parts, rests = shapes(first, false)
	hover(parts, rests, 24, FULL)
	Visuals.fetched[first] = os.clock() - began
	local all, spots = {}, {}
	for _, kind in others do
		local more, at = shapes(kind, true)
		table.move(more, 1, #more, #all + 1, all)
		table.move(at, 1, #at, #spots + 1, spots)
		task.wait()
	end
	hover(all, spots, 300, SPECK)
	for _, kind in others do
		Visuals.fetched[kind] = os.clock() - began
	end
end

function Visuals.start()
	for _, model in CollectionService:GetTagged("Vehicle") do
		task.spawn(add, model)
	end
	CollectionService:GetInstanceAddedSignal("Vehicle"):Connect(add)
	CollectionService:GetInstanceRemovedSignal("Vehicle"):Connect(function(model)
		cars[model :: Model] = nil
	end)
end

function Visuals.step(dt: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, car in cars do
		if not car.live then
			if (car.root.Position - eye).Magnitude > 700 then
				continue
			end
			readFeed(car, dt)
		end
		if car.ready then
			move(car, dt)
			local shade, spec = car.shade, Specs[car.kind]
			if shade then
				local ground = Shade.ground(car.feed.drop, spec.track, spec.wheelbase, spec.travel)
				shade.CFrame = if ground
					then Shade.at(car.root.CFrame * car.origin * ground)
					else CFrame.new(0, -4000, 0)
			end
		end
	end
end

return Visuals
