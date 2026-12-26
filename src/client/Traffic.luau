--!strict
-- Draws the other traffic: light copies of our own vehicles, moved smoothly between the server's reports.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fleet = require(Shared.Fleet)
local Glow = require(script.Parent.Glow)
local Look = require(Shared.Look)
local Models = require(Shared.Models)
local Net = require(Shared.Net)
local PAINTS = require(Shared.Paints)
local Rig = require(Shared.Drive.Rig)
local Sky = require(Shared.Sky)

local Shade = require(script.Parent.Shade)

local Traffic = {}
local KIND: { [string]: Fleet.Kind } = {}
for _, k in Fleet do
	KIND[k.name] = k
end
local rgb = Color3.fromRGB
local BEHIND = 0.22 -- seconds: drawn a little late, so there is always a next report to move towards
local STUD = Rig.STUD

type Shot = {
	time: number,
	position: Vector3,
	yaw: number,
	pitch: number,
	v: number,
	flags: number,
}
local STOP_ARM = math.rad(-90) -- from flat against the side to straight out
type Piece = { part: BasePart, rest: CFrame, wheel: number?, arm: boolean, pivot: Vector3 }
type Body = {
	kind: string,
	folder: Model,
	pieces: { Piece },
	lamps: { [string]: { BasePart } },
	lit: { [string]: boolean },
	paint: { BasePart },
	box: BasePart,
	shade: BasePart?,
	beam: { SpotLight },
	flare: { BillboardGui },
	dazzle: number,
}
export type Car = {
	id: number,
	kind: string,
	paint: number,
	shots: { Shot },
	body: Body?,
	making: boolean?,
	root: BasePart?,
	roll: number,
	dip: number,
	speed: number,
	horn: boolean,
	arm: number, -- the stop arm of a school bus: 0 folded, 1 out
	throttle: number,
	seen: number,
	feed: { running: boolean, rpm: number, throttle: number, speed: number },
}
local cars: { [number]: Car } = {}
Traffic.cars = cars
local spare: { [string]: { Body } } = {}
local home: Folder

-- What a lamp does to the eye when it points your way
local function flare(part: BasePart, side: number): BillboardGui
	local at = Instance.new("Attachment")
	at.Position = Vector3.new(side * part.Size.X * 0.4, 0, -part.Size.Z / 2 - 0.2)
	at.Parent = part
	local gui = Instance.new("BillboardGui")
	gui.Enabled, gui.LightInfluence, gui.ResetOnSpawn = false, 0, false
	gui.Adornee = at
	local label = Instance.new("ImageLabel")
	label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	label.ImageContent, label.ImageColor3 = Glow.picture(), rgb(255, 240, 212)
	label.Parent = gui
	gui.Parent = part
	return gui
end
local function dazzle(body: Body, much: number, far: number)
	if much < 0.02 then
		much = 0
	end
	if much == 0 and body.dazzle == 0 then
		return
	end
	body.dazzle = much
	for _, gui in body.flare do
		gui.Enabled = much > 0
		-- A lamp far off still fills more of the eye than its own size
		local size = 2.2 + 4.5 * much + far * 0.016
		gui.Size = UDim2.fromScale(size, size);
		(gui:FindFirstChildOfClass("ImageLabel") :: ImageLabel).ImageTransparency = 1 - much
	end
end

local function build(kind: string): Body?
	local shelf = spare[kind]
	local kept = shelf and table.remove(shelf)
	if kept then
		return kept
	end
	local template = Models.get(kind .. "Low")
	if not template then
		return nil
	end
	local spec = KIND[kind]
	local model = Instance.new("Model")
	model.Name = "Traffic"
	local body: Body = {
		kind = kind,
		folder = model,
		pieces = {},
		lamps = {},
		lit = {},
		paint = {},
		box = Instance.new("Part"),
		beam = {},
		flare = {},
		dazzle = 0,
	}
	for _, p in template:GetDescendants() do
		if p:IsA("BasePart") then
			local part = p:Clone()
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			local move = part:GetAttribute("Move")
			local wheel = if move == "Wheel_FL" or move == "Wheel_FR"
				then 1
				elseif move == "Wheel_RL" or move == "Wheel_RR" then 2
				else nil
			table.insert(body.pieces, {
				part = part,
				rest = p.CFrame,
				wheel = wheel,
				arm = move == "StopArm",
				pivot = part:GetAttribute("Pivot") or Vector3.zero,
			})
			if string.sub(part.Name, 1, 4) == "Lamp" then
				body.lamps[part.Name] = body.lamps[part.Name] or {}
				table.insert(body.lamps[part.Name], part)
				if part.Name == "LampHead" then
					local beam = Instance.new("SpotLight")
					beam.Face, beam.Angle, beam.Range = Enum.NormalId.Front, 62, 60
					beam.Brightness, beam.Color, beam.Enabled = 3.2, rgb(255, 236, 200), false
					beam.Parent = part
					table.insert(body.beam, beam)
					for side = -1, 1, 2 do
						table.insert(body.flare, flare(part, side))
					end
				end
			elseif part.Name == "Paint" then
				table.insert(body.paint, part)
			end
			part.Parent = model
		end
	end
	local box = body.box
	box.Name = "Box"
	box.Size = Vector3.new(spec.wide, spec.high - 0.25, spec.long - 0.1) / STUD
	box.Transparency, box.Anchored, box.CanQuery, box.CanTouch, box.CastShadow =
		1, true, false, false, false
	box.CollisionGroup = "Traffic" -- people walk into it; what it does to cars is worked out in Knock
	box.Parent = model
	model.Parent = home
	body.shade = Shade.new(kind, model)
	return body
end

local function light(body: Body, name: string, on: boolean)
	if body.lit[name] == on then
		return
	end
	body.lit[name] = on
	for _, p in body.lamps[name] or {} do
		local look = Look[name]
		if on then
			p.Material, p.Color = Enum.Material.Neon, (look and look.glow) or rgb(255, 255, 255)
		else
			p.Material, p.Color = Enum.Material.Glass, look and look.colour or rgb(200, 200, 200)
		end
	end
end

-- Out of sight, kept for the next car of its kind
local function put(body: Body)
	for _, p in body.pieces do
		p.part.CFrame = CFrame.new(0, -4000, 0)
	end
	body.box.CFrame = CFrame.new(0, -4000, 0)
	if body.shade then
		body.shade.CFrame = CFrame.new(0, -4000, 0)
	end
	for _, b in body.beam do
		b.Enabled = false
	end
	dazzle(body, 0, 0)
	spare[body.kind] = spare[body.kind] or {}
	table.insert(spare[body.kind], body)
end
local function drop(car: Car)
	local body = car.body
	if body then
		put(body)
		car.body, car.root = nil, nil
	end
end

local function hear(block: buffer)
	local now = buffer.readf64(block, 0)
	for i = 0, (buffer.len(block) - 8) // 20 - 1 do
		local o = 8 + i * 20
		local id, sort = buffer.readu8(block, o), Fleet[buffer.readu8(block, o + 1)]
		if not sort then
			continue
		end
		local kind = sort.name
		local position = Vector3.new(
			buffer.readf32(block, o + 4),
			buffer.readf32(block, o + 8),
			buffer.readf32(block, o + 12)
		)
		local car = cars[id]
		local last = car and car.shots[#car.shots]
		-- A number can be used again for a new car somewhere else
		if car and (car.kind ~= kind or last and (last.position - position).Magnitude > 90) then
			drop(car)
			cars[id], car = nil, nil
			last = nil
		end
		if not car then
			car = {
				id = id,
				kind = kind,
				paint = buffer.readu8(block, o + 2),
				shots = {},
				roll = 0,
				dip = 0,
				speed = 0,
				horn = false,
				arm = 0,
				throttle = 0,
				seen = now,
				feed = { running = true, rpm = 800, throttle = 0, speed = 0 },
			}
			cars[id] = car
		end
		if last and now <= last.time then
			continue -- arrived out of order
		end
		car.seen = now
		table.insert(car.shots, {
			time = now,
			position = position,
			yaw = buffer.readu16(block, o + 16) / 65535 * 2 * math.pi,
			pitch = buffer.readi8(block, o + 18) / 200,
			v = buffer.readu8(block, o + 19) / 2,
			flags = buffer.readu8(block, o + 3),
		})
		if #car.shots > 8 then
			table.remove(car.shots, 1)
		end
	end
end

local parts: { BasePart }, frames: { CFrame } = {}, {}
function Traffic.step(dt: number)
	if not Models.ready() then
		return
	end
	local now = workspace:GetServerTimeNow()
	local eye = workspace.CurrentCamera.CFrame.Position
	local at = now - BEHIND
	local rain, fog = workspace:GetAttribute("Rain") or 0, workspace:GetAttribute("Fog") or 0
	local dark = Sky.dark(workspace:GetAttribute("Clock") or 12, {
		cloud = workspace:GetAttribute("Cloud") or 0,
		rain = rain,
		snow = workspace:GetAttribute("Snowing") or 0,
		fog = fog,
	})
	local lamps = dark > 0.25 or rain > 0.15 or fog > 0.3
	local flash = now % 0.72 < 0.38
	table.clear(parts)
	table.clear(frames)
	for id, car in cars do
		if now - car.seen > 1.6 then
			drop(car)
			cars[id] = nil
			continue
		end
		local shots = car.shots
		local k = #shots
		while k > 1 and shots[k].time > at do
			k -= 1
		end
		local a, b = shots[k], shots[k + 1]
		local position, yaw, pitch, v, bend = a.position, a.yaw, a.pitch, a.v, 0
		if b then
			local t = math.clamp((at - a.time) / (b.time - a.time), 0, 1)
			local turn = (b.yaw - a.yaw + math.pi) % (2 * math.pi) - math.pi
			position, yaw = a.position:Lerp(b.position, t), a.yaw + turn * t
			pitch, v = a.pitch + (b.pitch - a.pitch) * t, a.v + (b.v - a.v) * t
			bend = turn / (b.time - a.time)
		else
			-- Nothing newer yet: carry on for a moment
			local late = math.clamp(at - a.time, 0, 0.3)
			position += (CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)).LookVector * a.v * late
		end
		local far = (position - eye).Magnitude
		if far > 1500 then
			drop(car)
			continue
		end
		if not car.body then
			-- Building may have to wait for the model, so it is done on the side and only once for each car
			if not car.making then
				car.making = true
				task.spawn(function()
					local body = build(car.kind)
					car.making = false
					if not body then
						return
					elseif cars[id] ~= car or car.body then
						put(body)
						return
					end
					car.body, car.root = body, body.box
					-- Most are a bit dusty, a few are filthy
					Models.soil(
						body.folder,
						0.12 + 0.88 * ((car.paint * 0.381 + #car.kind * 0.17) % 1) ^ 2.2
					)
					for _, p in body.paint do
						p.Color = PAINTS[(car.paint - 1) % #PAINTS + 1]
					end
				end)
			end
			if not car.body then
				continue
			end
		end
		local body = car.body :: Body
		local spec = KIND[car.kind]
		local pull = (v - car.speed) / math.max(dt, 1 / 240) * STUD
		car.speed = v
		local ease = 1 - math.exp(-dt * 5)
		car.dip += (math.clamp(pull * 0.0042, -0.026, 0.016) - car.dip) * ease
		car.roll += v * dt / (spec.radius / STUD)
		local base = CFrame.new(position) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
		local lean = math.clamp(bend * v * STUD * 0.006, -0.03, 0.03)
		local up = CFrame.new(0, 1.6, 0)
		local sprung = base * up * CFrame.Angles(car.dip, 0, -lean) * up:Inverse()
		local steer = if v > 0.5
			then math.clamp(math.atan(spec.base / STUD * bend / v), -0.6, 0.6)
			else 0
		local halted = bit32.btest(a.flags, 16)
		car.arm += math.clamp((if halted then 1 else 0) - car.arm, -dt / 1.1, dt / 1.1)
		for _, p in body.pieces do
			table.insert(parts, p.part)
			if p.wheel then
				local hub = CFrame.new(p.pivot)
				if p.wheel == 1 then
					hub *= CFrame.Angles(0, steer, 0)
				end
				table.insert(
					frames,
					base * hub * CFrame.Angles(-car.roll, 0, 0) * CFrame.new(-p.pivot) * p.rest
				)
			elseif p.arm then
				local swing = CFrame.Angles(0, car.arm * STOP_ARM, 0)
				table.insert(
					frames,
					sprung * CFrame.new(p.pivot) * swing * CFrame.new(-p.pivot) * p.rest
				)
			else
				table.insert(frames, sprung * p.rest)
			end
		end
		if body.shade then
			table.insert(parts, body.shade)
			table.insert(frames, Shade.at(base))
		end
		table.insert(parts, body.box)
		table.insert(frames, base * CFrame.new(0, (0.25 + spec.high / 2) / STUD, 0))

		local flags = a.flags
		car.horn = bit32.btest(flags, 8)
		light(body, "LampHead", lamps)
		light(body, "LampTail", lamps)
		light(body, "LampAmber", lamps) -- the marker lamps along a roof
		light(body, "LampBrake", bit32.btest(flags, 1))
		light(body, "LampIndL", bit32.btest(flags, 2) and flash)
		light(body, "LampIndR", bit32.btest(flags, 4) and flash)
		-- The lamps of a school bus flash in turn, left and right: amber as it pulls up, red while it stands
		local soon = bit32.btest(flags, 32)
		local turn = now % 1.1 < 0.55
		light(body, "LampWarnL", halted and turn)
		light(body, "LampWarnR", halted and not turn)
		light(body, "LampSoonL", soon and turn)
		light(body, "LampSoonR", soon and not turn)
		for _, beam in body.beam do
			beam.Enabled = lamps and dark > 0.25 and far < 450
			-- Without shadows the car behind lights your cabin straight through the bodywork
			beam.Shadows = far < 130
		end
		local facing = (eye - position).Unit:Dot(base.LookVector)
		dazzle(
			body,
			if lamps
					and dark > 0.25
					and far < 900
				then math.clamp((facing - 0.8) / 0.19, 0, 1) ^ 2 * math.min(1, dark * 1.2)
				else 0,
			far
		)
		-- For the ears: roughly what its engine is doing
		local speed = v * STUD
		car.throttle += (math.clamp(pull * 0.4 + 0.18, 0, 1) - car.throttle) * ease
		local f = car.feed
		f.speed, f.throttle = speed, car.throttle
		f.rpm = if speed < 1.5 then 780 else 1250 + (speed % 7.5) / 7.5 * (spec.top - 1250)
	end
	if #parts > 0 then
		local began = os.clock()
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		if os.clock() - began > 1 then
			warn(("moving %d parts of traffic took %.1f s"):format(#parts, os.clock() - began))
		end
	end
end

-- Where it touches the ground, midway between the axles
function Traffic.base(car: Car): CFrame?
	local root = car.root
	return if root
		then root.CFrame * CFrame.new(0, -(0.25 + KIND[car.kind].high / 2) / STUD, 0)
		else nil
end
function Traffic.colour(car: Car): Color3
	return PAINTS[(car.paint - 1) % #PAINTS + 1]
end

function Traffic.start()
	home = Instance.new("Folder")
	home.Name = "Traffic"
	home.Parent = workspace
	Net.Traffic.OnClientEvent:Connect(hear)
end

function Traffic.report(): string
	local n, drawn, eye, near = 0, 0, workspace.CurrentCamera.CFrame.Position, 1e9
	for _, c in cars do
		n += 1
		local root = c.root
		if root then
			drawn += 1
			near = math.min(near, (root.Position - eye).Magnitude)
		end
	end
	return `{n} known, {drawn} drawn, nearest {math.round(near)} studs`
end

return Traffic
