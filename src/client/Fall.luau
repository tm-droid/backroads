--!strict
--[[
Rain, snow, tyre spray and wet or white roads, on the player's own screen.
Drops are real pieces moved through a box round the camera, so they slant and stretch with your own speed, as they do
through a windscreen, and none fall inside the car.
]]
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Models = require(Shared.Models)
local Rig = require(Shared.Drive.Rig)
local Driver = require(script.Parent.Driver)
local Visuals = require(script.Parent.Visuals)

local Fall = {}
local MOST = 420
local BOX = Vector3.new(56, 30, 56) -- studs round a point ahead of the camera
local AWAY = CFrame.new(0, -5000, 0)
local RAIN, SNOW = 8.5 / Rig.STUD, 1.3 / Rig.STUD -- how fast they fall, studs a second

local drops: { BasePart }, at: { Vector3 }, seed: { number } = {}, {}, {}
local frames: { CFrame } = {}
local lastEye = Vector3.zero
local eyeSpeed = Vector3.zero
local shape = "" -- what the drops look like now
local random = Random.new()

local function wrap(v: number, centre: number, size: number): number
	return centre + (v - centre + size / 2) % size - size / 2
end

local function look(kind: string)
	if shape == kind then
		return
	end
	shape = kind
	for i, p in drops do
		if kind == "snow" then
			p.Shape = Enum.PartType.Ball
			local s = 0.04 + 0.05 * seed[i]
			p.Size, p.Color, p.Transparency =
				Vector3.new(s, s, s), Color3.fromRGB(238, 242, 248), 0.15
			p.Material = Enum.Material.SmoothPlastic
		else
			p.Shape = Enum.PartType.Block
			p.Size, p.Color, p.Transparency =
				Vector3.new(0.028, 0.028, 1), Color3.fromRGB(206, 216, 226), 0.62
			p.Material = Enum.Material.SmoothPlastic
		end
	end
end

local function read(name: string): number
	return workspace:GetAttribute(name) or 0
end

-- The inside of the car we sit in, so that it stays dry
local function shelter(): (CFrame?, Vector3)
	local ride = Driver.ride
	if ride then
		return ride.root.CFrame, Vector3.new(3.1, 5.2, 5.4)
	end
	return nil, Vector3.zero
end

local function fall(dt: number, rain: number, snow: number)
	local camera = workspace.CurrentCamera
	local eye = camera.CFrame.Position
	local moved = (eye - lastEye) / math.max(dt, 1e-3)
	lastEye = eye
	if moved.Magnitude < 400 then
		eyeSpeed += (moved - eyeSpeed) * (1 - math.exp(-8 * dt))
	end
	local amount = math.max(rain, snow)
	local count = if amount < 0.03
		then 0
		else math.floor(MOST * math.clamp(0.25 + 0.75 * amount, 0, 1))
	if count == 0 and shape == "" then
		return
	end
	local snowing = snow > rain
	look(if count == 0 then "" else if snowing then "snow" else "rain")
	local wind = Vector3.new(1.6, 0, 0.9) / Rig.STUD * (0.4 + 0.6 * amount)
	local fallSpeed = if snowing then SNOW else RAIN
	-- Look ahead of the car, where the drops that matter are
	local centre = eye
		+ camera.CFrame.LookVector * Vector3.new(16, 0, 16)
		+ eyeSpeed * Vector3.new(0.12, 0, 0.12)
	local inside, half = shelter()
	local clock = os.clock()
	for i = 1, MOST do
		if i > count then
			frames[i] = AWAY
			continue
		end
		local drift = wind
		if snowing then
			local s = seed[i] * 40
			drift += Vector3.new(math.sin(clock * 1.3 + s), 0, math.cos(clock * 1.1 + s * 1.7)) * 2.2
		end
		local v = drift - Vector3.new(0, fallSpeed * (0.85 + 0.3 * seed[i]), 0)
		local p = at[i] + v * dt
		p = Vector3.new(
			wrap(p.X, centre.X, BOX.X),
			wrap(p.Y, eye.Y + 4, BOX.Y),
			wrap(p.Z, centre.Z, BOX.Z)
		)
		at[i] = p
		local hidden = false
		if inside then
			local l = inside:PointToObjectSpace(p)
			hidden = math.abs(l.X) < half.X and math.abs(l.Y) < half.Y and math.abs(l.Z) < half.Z
		end
		if hidden or (p - eye).Magnitude < 5 then -- one by your ear would be a bar across the view
			frames[i] = AWAY
		elseif snowing then
			frames[i] = CFrame.new(p)
		else
			frames[i] = CFrame.lookAlong(p, (v - eyeSpeed).Unit)
		end
	end
	if shape == "rain" then
		-- A shutter's worth of travel: long streaks at speed, short ones standing still
		local long = math.clamp((Vector3.yAxis * RAIN + eyeSpeed).Magnitude / 42, 0.7, 3.2)
		if math.abs(drops[1].Size.Z - long) > 0.12 then
			for _, p in drops do
				p.Size = Vector3.new(0.028, 0.028, long)
			end
		end
	end
	workspace:BulkMoveTo(drops, frames, Enum.BulkMoveMode.FireCFrameChanged)
end

-- Spray thrown up behind each car's wheels on a wet road
local mist: { [Model]: { ParticleEmitter } } = {}
local function spray(wet: number)
	for model, car in Visuals.cars do
		local list = mist[model]
		if not list and car.ready then
			list = {}
			for side = -1, 1, 2 do
				local a = Instance.new("Attachment")
				a.Position = Vector3.new(
					side * car.root.Size.X * 0.42,
					-car.root.Size.Y / 2 + 0.4,
					car.root.Size.Z * 0.38
				)
				local e = Instance.new("ParticleEmitter")
				e.Texture = "rbxasset://textures/particles/smoke_main.dds"
				e.Color = ColorSequence.new(Color3.fromRGB(196, 204, 212))
				e.Size = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0.5),
					NumberSequenceKeypoint.new(1, 4.5),
				})
				e.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0.86),
					NumberSequenceKeypoint.new(1, 1),
				})
				e.Lifetime = NumberRange.new(0.35, 0.8)
				e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Back, Vector2.new(24, 24)
				e.Drag, e.Rate, e.LightInfluence, e.Rotation = 2, 0, 1, NumberRange.new(0, 360)
				e.Parent = a
				a.Parent = car.root
				table.insert(list, e)
			end
			mist[model] = list
		end
		if list then
			local speed = car.root.AssemblyLinearVelocity.Magnitude * Rig.STUD
			local much = math.clamp((speed - 6) / 20, 0, 1) * math.clamp(wet * 1.5 - 0.3, 0, 1)
			for _, e in list do
				e.Rate = 45 * much
				e.Speed = NumberRange.new(speed * 0.5, speed * 1.2)
			end
		end
	end
	for model in mist do
		if not model.Parent then
			mist[model] = nil
		end
	end
end

-- Roads: four ready-made surfaces from dry to soaked, and darker as they wet; snow whitens them
local step = -1
local ground: { [Enum.Material]: Color3 } = {}
for _, m in { "Grass", "LeafyGrass", "Ground", "Mud", "Rock" } do
	local material = (Enum.Material :: any)[m]
	ground[material] = workspace.Terrain:GetMaterialColor(material)
end
local function roads(wet: number, snow: number)
	local now = math.round(wet * 3) + math.round(snow * 8) * 10
	if now == step then
		return
	end
	step = now
	-- Grass and earth go pale under snow, and darker in the wet
	for material, colour in ground do
		local c = colour:Lerp(Color3.fromRGB(232, 236, 242), 0.85 * snow)
		workspace.Terrain:SetMaterialColor(material, c:Lerp(Color3.new(), 0.22 * wet * (1 - snow)))
	end
	for _, part in CollectionService:GetTagged("Road") do
		Models.wet(part :: BasePart, math.round(wet * 3) / 3, math.round(snow * 8) / 8)
	end
end

local lanes = -1
local function tracks(wet: number, snow: number, rain: number, snowing: number)
	local now = math.round(wet * 30)
		+ math.round(snow * 30) * 100
		+ math.round(snowing * 5) * 1e4
		+ (if rain < 0.08 then 1e5 else 0)
	if now ~= lanes then
		lanes = now
		for _, part in CollectionService:GetTagged("Road") do
			Models.tracks(part :: BasePart, wet, snow, rain, snowing)
		end
	end
end

local since = 0
function Fall.step(dt: number)
	fall(dt, read("Rain"), read("Snowing"))
	since += dt
	if since > 0.2 then
		since = 0
		spray(read("Wet"))
		roads(read("Wet"), read("Snow"))
		tracks(read("Wet"), read("Snow"), read("Rain"), read("Snowing"))
	end
end

function Fall.start()
	local folder = Instance.new("Folder")
	folder.Name = "Fall"
	for i = 1, MOST do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow =
			true, false, false, false, false
		p.CFrame = AWAY
		p.Parent = folder
		drops[i], frames[i], seed[i] = p, AWAY, random:NextNumber()
		at[i] = Vector3.new(
			random:NextNumber(-28, 28),
			random:NextNumber(-15, 15),
			random:NextNumber(-28, 28)
		)
	end
	folder.Parent = workspace
	CollectionService:GetInstanceAddedSignal("Road"):Connect(function()
		step, lanes = -1, -1
	end)
end

return Fall
