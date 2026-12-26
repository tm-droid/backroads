--!strict
-- What tyres do to the road and the air: black lines from locked or spinning wheels, their smoke, dust off dry gravel,
-- spray and powder snow behind the traffic, and old skid marks where people brake late for a junction.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Chassis = require(Shared.Drive.Chassis)
local County = require(Shared.County)
local Junctions = require(Shared.County.Junctions)
local Models = require(Shared.Models)
local Rig = require(Shared.Drive.Rig)
local Rng = require(Shared.County.Rng)
local Glow = require(script.Parent.Glow)
local Traffic = require(script.Parent.Traffic)
local Visuals = require(script.Parent.Visuals)
local Marks = {}

local STUD = Rig.STUD
local MOST = 260 -- pieces of our own marks, the oldest used again
local WIDE = 0.165 / STUD
local BLACK = Color3.fromRGB(20, 20, 21)
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local HARD = { Tarmac = true, Concrete = true }
local LOOSE = { Gravel = 1, Dirt = 0.8 }

local folder: Folder
local floor = RaycastParams.new()
floor.FilterType = Enum.RaycastFilterType.Include

local function read(name: string): number
	return workspace:GetAttribute(name) or 0
end

-- One print, used by every piece: soft at the sides, darker under the shoulders of the tyre, with thin tread lines.
-- It is the same all along, so pieces join without a seam.
local cut: MeshPart? = nil
local function tread(): MeshPart?
	local model = Models.get("Puddle")
	local flat = model and model:FindFirstChildOfClass("MeshPart")
	if not flat then
		return nil
	end
	local wide, long = 64, 8
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(wide, long) })
	local bytes = buffer.create(wide * long * 4)
	for x = 0, wide - 1 do
		local u = math.abs((x + 0.5) / wide * 2 - 1)
		local a = math.clamp((1 - u) / 0.16, 0, 1) * (0.62 + 0.38 * u * u)
		if x % 13 < 2 then
			a *= 0.45
		end
		a *= 0.8 + 0.2 * Rng.even(x, 3, 17)
		for y = 0, long - 1 do
			buffer.writeu32(
				bytes,
				(y * wide + x) * 4,
				bit32.bor(0x161515, bit32.lshift(math.floor(a * 255), 24))
			)
		end
	end
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(wide, long), bytes)
	local part = flat:Clone()
	part:ClearAllChildren()
	part.Name = "Skid"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow =
		true, false, false, false, false
	local skin = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = Content.fromObject(image),
		NormalMap = Glow.plain(0xFFFF8080),
		RoughnessMap = Glow.plain(0xFFC8C8C8),
		MetalnessMap = Glow.plain(0xFF000000),
	})
	skin.AlphaMode = Enum.AlphaMode.Transparency
	skin.Parent = part
	return part
end
local function strip(): BasePart
	local p: BasePart
	if cut then
		p = cut:Clone()
	else
		p = Instance.new("Part")
		p.Name = "Skid"
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow =
			true, false, false, false, false
		p.Material, p.Color = Enum.Material.SmoothPlastic, BLACK
	end
	p.Parent = folder
	return p
end
local function lay(p: BasePart, from: Vector3, to: Vector3, up: Vector3, much: number)
	local long = (to - from).Magnitude
	-- Hardly any overlap: where two pieces lie on each other a dark bar shows
	p.Size = Vector3.new(WIDE, 0.05, long + 0.01)
	-- Over the paint, which lies 0.055 up
	p.CFrame = CFrame.lookAt((from + to) / 2 + up * 0.065, to + up * 0.065, up)
	p.Transparency = 1 - much
end

-- Our own marks and smoke
local pieces: { BasePart } = {}
local nextPiece = 1
local last: { Vector3? } = {}
local puffs: { { at: Attachment, smoke: ParticleEmitter } } = {}
local function own()
	local car: Visuals.Car? = nil
	for _, c in Visuals.cars do
		if c.live then
			car = c
		end
	end
	local clean = 1 - math.clamp(math.max(read("Wet") * 1.6, read("Snow") * 4), 0, 1)
	for i = 1, 4 do
		local much = 0
		if car and car.ready then
			local chassis = car.chassis
			local wheel = chassis.state.wheels[i]
			local quick =
				math.max(math.abs(chassis.speed), math.abs(wheel.spin * chassis.spec.radius))
			if wheel.load > 0 and quick > 2 and HARD[chassis.surface[i]] then
				much = math.clamp((wheel.slip - 1.15) / 1.4, 0, 1) * clean
			end
			local here = chassis.contactAt[i]
			if much > 0.03 then
				local from = last[i]
				if not from then
					last[i] = here
				else
					local far = (here - from).Magnitude
					if far > 6 then
						last[i] = here
					elseif far > 0.8 then
						local p = pieces[nextPiece]
						if not p then
							p = strip()
							pieces[nextPiece] = p
						end
						nextPiece = nextPiece % MOST + 1
						lay(p, from, here, car.root.CFrame.UpVector, 0.22 + 0.5 * much)
						last[i] = here
					end
				end
			else
				last[i] = nil
			end
			puffs[i].at.WorldPosition = here
		end
		puffs[i].smoke.Rate = if much > 0.35 then 34 * much else 0
	end
end

-- A cloud behind a car: brown off gravel, white off snow, grey off a wet road
type Cloud = { emitter: ParticleEmitter, kind: string, rate: number }
local clouds: { [BasePart]: Cloud } = {}
local COLOURS = {
	dust = Color3.fromRGB(176, 160, 134),
	snow = Color3.fromRGB(236, 240, 246),
	spray = Color3.fromRGB(196, 204, 212),
}
local function cloud(root: BasePart): Cloud
	local at = Instance.new("Attachment")
	at.Position = Vector3.new(0, -root.Size.Y / 2 + 0.3, root.Size.Z * 0.4)
	at.Parent = root
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.LightInfluence, e.Rate = SMOKE, 1, 0
	e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Back, Vector2.new(38, 16)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-25, 25)
	e.Drag, e.Acceleration = 1.4, Vector3.new(0, 0.9, 0)
	e.Parent = at
	return { emitter = e, kind = "", rate = 0 }
end
local function become(c: Cloud, kind: string)
	if c.kind == kind then
		return
	end
	c.kind = kind
	local e = c.emitter
	local dust = kind == "dust"
	e.Color = ColorSequence.new(COLOURS[kind])
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, if dust then 2.2 else 1.2),
		NumberSequenceKeypoint.new(1, if dust then 17 else 7),
	})
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.08, if dust then 0.72 else 0.84),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = if dust then NumberRange.new(2.2, 4.6) else NumberRange.new(0.5, 1.1)
end
local function behind(root: BasePart, speed: number, ours: boolean)
	local c = clouds[root]
	local eye = workspace.CurrentCamera.CFrame.Position
	if speed < 5 or (root.Position - eye).Magnitude > 700 then
		if c and c.rate > 0 then
			c.rate, c.emitter.Rate = 0, 0
		end
		return
	end
	local hit =
		workspace:Raycast(root.Position + Vector3.new(0, 2, 0), Vector3.new(0, -12, 0), floor)
	local surface = if hit then Chassis.surfaceOf(hit) else "Tarmac"
	local wet, snow = read("Wet"), read("Snow")
	local kind, much = "dust", 0
	if snow > 0.3 then
		kind, much = "snow", 0.7 * snow
	elseif LOOSE[surface] then
		much = LOOSE[surface] * math.clamp(1 - wet * 3, 0, 1)
	elseif wet > 0.25 and not ours then -- our own wheels have their spray in Fall
		kind, much = "spray", wet
	end
	much *= math.clamp((speed - 5) / 14, 0, 1)
	if not c then
		if much <= 0 then
			return
		end
		c = cloud(root)
		clouds[root] = c
	end
	become(c, kind)
	c.rate = math.round(24 * much)
	c.emitter.Rate = c.rate
	c.emitter.Speed = NumberRange.new(1, 3 + speed * 0.25)
end

-- Old marks before junctions: the same ones for everybody, laid as the road comes near
local spots: { { at: Vector3, leg: Junctions.Leg, seed: number, parts: { BasePart }? } } = {}
local function find()
	local n = 0
	for _, leg in County.load().legs do
		n += 1
		if Rng.even(n, 71, 5) < 0.62 and leg.road.len > leg.stop + 90 then
			local x, z = Junctions.point(leg, leg.stop + 12, 0)
			table.insert(spots, { at = Vector3.new(x, 0, z), leg = leg, seed = n })
		end
	end
end
local function old(spot: any): { BasePart }?
	local leg, made = spot.leg, {}
	for k = 1, if Rng.even(spot.seed, 72, 5) < 0.4 then 2 else 1 do
		local function pick(i: number): number
			return Rng.even(spot.seed, k * 10 + i, 6)
		end
		local begin, long = leg.stop + 2 + 14 * pick(1), 16 + 34 * pick(2)
		local drift, much = (pick(3) - 0.5) * 2.4, 0.10 + 0.20 * pick(4)
		-- People arrive on the side that is left as you leave
		local lane = -Junctions.half(leg, begin, false) * 0.5 + (pick(5) - 0.5) * 1.5
		for side = -1, 1, 2 do
			local from: Vector3? = nil
			local steps = math.ceil(long / 5)
			for i = 0, steps do
				local t = i / steps
				local x, z = Junctions.point(
					leg,
					begin + long * t,
					lane + side * 0.72 / STUD + drift * (1 - t) ^ 2
				)
				local hit =
					workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), floor)
				if
					not hit
					or not HARD[Chassis.surfaceOf(hit)]
					or hit.Material == Enum.Material.Water
				then
					for _, p in made do
						p:Destroy()
					end
					return if hit then {} else nil
				end
				if from then
					local p = strip()
					lay(p, from, hit.Position, hit.Normal, much * (1 - 0.75 * t))
					table.insert(made, p)
				end
				from = hit.Position
			end
		end
	end
	return made
end

local since, turn = 0, 0
function Marks.step(dt: number)
	if not folder then
		return
	end
	own()
	since += dt
	if since < 0.2 then
		return
	end
	since = 0
	for _, car in Visuals.cars do
		if car.ready then
			behind(car.root, car.root.AssemblyLinearVelocity.Magnitude * STUD, true)
		end
	end
	for _, car in Traffic.cars do
		if car.root then
			behind(car.root, car.speed * STUD, false)
		end
	end
	for root, c in clouds do
		if not root:IsDescendantOf(workspace) then
			clouds[root] = nil
		elseif c.rate > 0 and root.Position.Y < -1000 then -- a car that was put away
			c.rate, c.emitter.Rate = 0, 0
		end
	end
	local eye = workspace.CurrentCamera.CFrame.Position * Vector3.new(1, 0, 1)
	local hidden = read("Snow") > 0.35
	for _ = 1, math.min(#spots, 12) do
		turn = turn % #spots + 1
		local spot = spots[turn]
		local far = (spot.at - eye).Magnitude
		if not spot.parts and far < 420 and not hidden then
			spot.parts = old(spot)
			break
		elseif spot.parts and (far > 520 or hidden) then
			for _, p in spot.parts do
				p:Destroy()
			end
			spot.parts = nil
		end
	end
end

function Marks.report(): string
	local laid, oldOnes, rising = 0, 0, 0
	for _ in pieces do
		laid += 1
	end
	for _, s in spots do
		oldOnes += if s.parts and #s.parts > 0 then 1 else 0
	end
	for _, c in clouds do
		rising += if c.rate > 0 then 1 else 0
	end
	return `{laid} pieces of skid, {oldOnes} of {#spots} old marks near, {rising} clouds`
end

function Marks.start()
	local ok, made = pcall(tread)
	cut = if ok then made else nil
	local home = Instance.new("Folder")
	home.Name = "Marks"
	home.Parent = workspace
	floor.FilterDescendantsInstances =
		{ workspace:WaitForChild("County"):WaitForChild("Floor"), workspace.Terrain }
	for i = 1, 4 do
		local at = Instance.new("Attachment")
		at.Parent = workspace.Terrain
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.LightInfluence, e.Rate = SMOKE, 1, 0
		e.Color = ColorSequence.new(Color3.fromRGB(214, 214, 216))
		e.Size = NumberSequence.new(1.2, 8)
		e.Transparency = NumberSequence.new(0.72, 1)
		e.Lifetime, e.Speed = NumberRange.new(0.9, 1.9), NumberRange.new(1, 4)
		e.SpreadAngle, e.Rotation = Vector2.new(50, 50), NumberRange.new(0, 360)
		e.Drag, e.Acceleration = 1.5, Vector3.new(0, 1.6, 0)
		e.Parent = at
		puffs[i] = { at = at, smoke = e }
	end
	find()
	folder = home -- last: from here on every frame uses all of the above
end

return Marks
