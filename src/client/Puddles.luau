--!strict
-- Water standing at the edge of the road after enough rain: it spreads as the road gets wetter, mirrors the sky, and
-- flies up when a wheel goes through. Where the puddles lie is fixed, so you learn the dips on your own road.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Models = require(Shared.Models)
local Rng = require(Shared.County.Rng)
local Roads = require(Shared.County.Roads)
local Driver = require(script.Parent.Driver)
local Glow = require(script.Parent.Glow)
local Visuals = require(script.Parent.Visuals)

local Puddles = {}
Puddles.struck = 0 -- how hard water is hitting the arches of your car, 0 to 1; Sound lets it fade
local EVERY, SEEN, MOST = 85, 430, 26
local SIDE = 128
local SHAPES = 3
type Spot = {
	at: Vector3,
	look: Vector3,
	up: Vector3,
	wide: number,
	long: number,
	shape: number,
	need: number,
}
local spots: { Spot } = {}
local pools: { [Spot]: BasePart } = {}
local spare: { { BasePart } } = {}
local shapes: { MeshPart } = {}
local folder: Folder
local splash: { { at: Attachment, spray: ParticleEmitter, last: number } } = {}

-- A blot with a ragged, soft edge
local function picture(seed: number): EditableImage
	local size = Vector2.new(SIDE, SIDE)
	local colour = AssetService:CreateEditableImage({ Size = size })
	local bytes = buffer.create(SIDE * SIDE * 4)
	for y = 0, SIDE - 1 do
		for x = 0, SIDE - 1 do
			local u, v = (x + 0.5) / SIDE * 2 - 1, (y + 0.5) / SIDE * 2 - 1
			local turn = math.atan2(v, u)
			local ragged = 0.74
				+ 0.20 * math.noise(math.cos(turn) * 1.6, math.sin(turn) * 1.6, seed * 7.3)
				+ 0.12 * math.noise(u * 5, v * 5, seed * 3.1)
			local a = math.clamp((ragged - math.sqrt(u * u + v * v)) / 0.16, 0, 1)
			-- Muddy at the rim, dark where it is deep
			local c = math.floor(38 + 34 * (1 - a))
			buffer.writeu32(
				bytes,
				(y * SIDE + x) * 4,
				bit32.bor(
					c,
					bit32.lshift(math.floor(c * 0.95), 8),
					bit32.lshift(math.floor(c * 0.86), 16),
					bit32.lshift(math.floor(a * 236), 24)
				)
			)
		end
	end
	colour:WritePixelsBuffer(Vector2.zero, size, bytes)
	return colour
end
local function plan()
	for r, road in County.load().roads do
		if (road.surface or Roads.class(road, road.len / 2).surface) ~= "asphalt" then
			continue
		end
		for s = 60, road.len - 60, EVERY do
			local k = s // EVERY
			local function pick(i: number): number
				return Rng.even(r * 997 + k, i, 91)
			end
			if pick(1) > 0.42 then
				continue
			end
			local at = s + 40 * pick(2)
			local side = if pick(3) < 0.5 then -1 else 1
			local edge = Roads.read(road, if side > 0 then road.pr else road.pl, at)
			local wide = 2.6 + 3.2 * pick(4)
			local o = side * (edge - wide * 0.42)
			local x, z, hx, hz = Roads.at(road, at)
			local px, pz = Roads.point(road, at, o)
			if not (x and px) then
				continue
			end
			table.insert(spots, {
				at = Vector3.new(px, Roads.surface(road, at, o), pz),
				look = Vector3.new(hx, 0, hz),
				up = Vector3.yAxis,
				wide = wide,
				long = wide * (1.8 + 1.8 * pick(5)),
				shape = 1 + math.floor(pick(6) * (SHAPES - 0.01)),
				need = 0.35 + 0.4 * pick(7),
			})
		end
	end
end

local floor = RaycastParams.new()
floor.FilterType = Enum.RaycastFilterType.Include
local since, turn = 0, 0
function Puddles.step(dt: number)
	if #shapes < SHAPES then
		return
	end
	local wet, snow = workspace:GetAttribute("Wet") or 0, workspace:GetAttribute("Snow") or 0
	since += dt
	if since > 0.1 then
		since = 0
		local eye = workspace.CurrentCamera.CFrame.Position
		local count = 0
		for _ in pools do
			count += 1
		end
		for _ = 1, math.min(#spots, 60) do
			turn = turn % #spots + 1
			local spot = spots[turn]
			local pool = pools[spot]
			local far = ((spot.at - eye) * Vector3.new(1, 0, 1)).Magnitude
			local full = math.clamp((wet - spot.need) / 0.3, 0, 1)
			local want = far < SEEN and full > 0 and snow < 0.3
			if want and not pool and count < MOST then
				local hit =
					workspace:Raycast(spot.at + Vector3.yAxis * 4, Vector3.yAxis * -8, floor)
				if hit then
					spot.at, spot.up = hit.Position, hit.Normal
					pool = table.remove(spare[spot.shape]) or shapes[spot.shape]:Clone()
					pools[spot], count = pool :: BasePart, count + 1
					(pool :: BasePart).Parent = folder
				end
			end
			if pool and not want then
				pools[spot], count = nil, count - 1
				pool.Parent = nil
				table.insert(spare[spot.shape], pool)
			elseif pool then
				local grown = 0.35 + 0.65 * math.sqrt(full)
				local size = Vector3.new(spot.wide * grown, 0.01, spot.long * grown)
				if
					(pool.Size - size).Magnitude > 0.1
					or (pool.Position - spot.at).Magnitude > 1
				then
					pool.Size = size
					pool.CFrame = CFrame.lookAlong(spot.at + spot.up * 0.075, spot.look, spot.up)
				end
			end
		end
	end
	-- Wheels through the water
	for _, car in Visuals.cars do
		if not (car.live and car.ready) then
			continue
		end
		local quick = math.abs(car.chassis.speed)
		for i = 1, 4 do
			local s = splash[i]
			if quick < 4 or os.clock() - s.last < 0.12 or car.chassis.state.wheels[i].load <= 0 then
				continue
			end
			local here = car.chassis.contactAt[i]
			for spot, pool in pools do
				local off = pool.CFrame:PointToObjectSpace(here)
				if
					(off.X / pool.Size.X) ^ 2 + (off.Z / pool.Size.Z) ^ 2 < 0.13
					and math.abs(off.Y) < 2
				then
					s.last = os.clock()
					if car == Driver.ride then
						Puddles.struck = math.max(Puddles.struck, math.min(1, quick / 24))
					end
					s.at.WorldPosition = here
					s.spray.Speed = NumberRange.new(3 + quick * 0.4, 6 + quick * 0.9)
					s.spray:Emit(math.floor(6 + quick * 0.9))
					break
				end
			end
		end
	end
end

function Puddles.report(): string
	local n, near = 0, math.huge
	for spot in pools do
		n += 1
		near = math.min(near, (spot.at - workspace.CurrentCamera.CFrame.Position).Magnitude)
	end
	return `{#spots} places, {n} puddles out, nearest {math.floor(math.min(near, 9999))} studs`
end

function Puddles.start()
	floor.FilterDescendantsInstances = { workspace:WaitForChild("County"):WaitForChild("Floor") }
	folder = Instance.new("Folder")
	folder.Name = "Puddles"
	folder.Parent = workspace
	for i = 1, 4 do
		local at = Instance.new("Attachment")
		at.Parent = workspace.Terrain
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.LightInfluence, e.Rate = "rbxasset://textures/particles/smoke_main.dds", 1, 0
		e.Color = ColorSequence.new(Color3.fromRGB(186, 194, 200))
		e.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.35),
			NumberSequenceKeypoint.new(1, 2.4),
		})
		e.Transparency = NumberSequence.new(0.55, 1)
		e.Lifetime, e.SpreadAngle = NumberRange.new(0.3, 0.65), Vector2.new(62, 62)
		e.Acceleration, e.Rotation = Vector3.new(0, -34, 0), NumberRange.new(0, 360)
		e.EmissionDirection = Enum.NormalId.Top
		e.Parent = at
		splash[i] = { at = at, spray = e, last = 0 }
	end
	plan()
	-- The flat shape comes from the server: a mesh built here would take most of what a player may have
	local model = Models.get("Puddle")
	local flat = model and model:FindFirstChildOfClass("MeshPart")
	if not flat then
		return
	end
	local normal, rough, metal =
		Glow.plain(0xFFFF8080), Glow.plain(0xFF0A0A0A), Glow.plain(0xFF000000)
	for i = 1, SHAPES do
		spare[i] = {}
		local part = flat:Clone()
		part:ClearAllChildren()
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow =
			true, false, false, false, false
		local s = AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = Content.fromObject(picture(i)),
			NormalMap = normal,
			RoughnessMap = rough,
			MetalnessMap = metal,
		})
		s.AlphaMode = Enum.AlphaMode.Transparency
		s.Parent = part
		shapes[i] = part
	end
end

return Puddles
