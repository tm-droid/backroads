--!strict
-- Birds in the sky by day: Canada geese crossing southwards in a V, as they do in October, and hawks circling on still
-- wings over the fields. Where they are follows from the server's clock, so everybody sees the same ones.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Rng = require(Shared.County.Rng)

local Birds = {}
local SEEN = 1500 -- studs
local GEESE, FLOCKS = 17, 4
local PACE = 58 -- studs a second, about 36 mph
local CELL = 2100 -- studs between hawks
local AWAY = CFrame.new(0, -4000, 0)
local rgb = Color3.fromRGB

type Bird = { body: { BasePart }, left: BasePart, right: BasePart, tipL: BasePart, tipR: BasePart }
local folder: Folder
local flocks: { { birds: { Bird }, shown: boolean } } = {}
local hawks: { Bird } = {}
local parts: { BasePart }, frames: { CFrame } = {}, {}

local function piece(size: Vector3, colour: Color3, round: boolean?): BasePart
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow =
		true, false, false, false, false
	p.Material, p.Color, p.Size, p.CFrame = Enum.Material.SmoothPlastic, colour, size, AWAY
	if round then
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	end
	p.Parent = folder
	return p
end
-- Life size, but the wings a little deep so that they still show from the road
local function goose(): Bird
	local brown, black = rgb(98, 86, 72), rgb(28, 27, 26)
	return {
		body = {
			piece(Vector3.new(0.85, 0.8, 2.3), brown, true),
			piece(Vector3.new(0.3, 0.3, 1.7), black, true),
		},
		left = piece(Vector3.new(1.5, 0.08, 1.1), brown),
		right = piece(Vector3.new(1.5, 0.08, 1.1), brown),
		tipL = piece(Vector3.new(1.5, 0.06, 0.7), black),
		tipR = piece(Vector3.new(1.5, 0.06, 0.7), black),
	}
end
local function hawk(): Bird
	local dark, pale = rgb(74, 56, 42), rgb(168, 152, 130)
	return {
		body = {
			piece(Vector3.new(0.6, 0.55, 1.7), dark, true),
			piece(Vector3.new(0.9, 0.06, 0.8), rgb(150, 84, 52)),
		},
		left = piece(Vector3.new(1.3, 0.07, 1.0), pale),
		right = piece(Vector3.new(1.3, 0.07, 1.0), pale),
		tipL = piece(Vector3.new(1.2, 0.05, 0.75), dark),
		tipR = piece(Vector3.new(1.2, 0.05, 0.75), dark),
	}
end

-- `lift` is how far the wings are up, in radians; the tips lag behind and bend further
local function pose(b: Bird, base: CFrame, second: CFrame, lift: number, tip: number)
	local wide, out = b.left.Size.X, b.tipL.Size.X
	table.insert(parts, b.body[1])
	table.insert(frames, base)
	table.insert(parts, b.body[2])
	table.insert(frames, base * second)
	for side = -1, 1, 2 do
		local joint = base * CFrame.new(side * 0.25, 0.15, -0.1) * CFrame.Angles(0, 0, side * lift)
		table.insert(parts, if side < 0 then b.left else b.right)
		table.insert(frames, joint * CFrame.new(side * wide / 2, 0, 0))
		table.insert(parts, if side < 0 then b.tipL else b.tipR)
		table.insert(
			frames,
			joint
				* CFrame.new(side * wide, 0, 0)
				* CFrame.Angles(0, -side * 0.28, side * tip)
				* CFrame.new(side * out / 2, 0, 0)
		)
	end
end
local function hide(b: Bird)
	for _, p in { b.body[1], b.body[2], b.left, b.right, b.tipL, b.tipR } do
		table.insert(parts, p)
		table.insert(frames, AWAY)
	end
end

local NECK, TAIL = CFrame.new(0, 0.12, -1.7), CFrame.new(0, 0, 1.1)
local function flock(i: number, now: number, eye: Vector3, up: boolean)
	local f, half = flocks[i], County.load().half
	local long = 2 * half + 2 * SEEN
	local turn = now * PACE / long + i / FLOCKS
	local n, along = math.floor(turn), turn % 1
	local x = (Rng.even(n, i, 41) * 2 - 1) * half * 0.9
	local z = -half - SEEN + long * along -- north to south
	x += math.sin(along * 9 + i) * 90
	local high = 330 + 170 * Rng.even(n, i, 42)
	local way = Vector3.new(math.cos(along * 9 + i) * 90 * 9 / long, 0, 1).Unit
	local lead = Vector3.new(x, high, z)
	local far = ((lead - eye) * Vector3.new(1, 0, 1)).Magnitude
	if not up or far > SEEN then
		if f.shown then
			f.shown = false
			for _, b in f.birds do
				hide(b)
			end
		end
		return
	end
	f.shown = true
	local base = CFrame.lookAlong(lead, way)
	local count = 11 + math.floor(6.9 * Rng.even(n, i, 43))
	for k, b in f.birds do
		if k > count then
			hide(b)
			continue
		end
		-- One arm of the V is longer than the other, and nobody holds station exactly
		local arm = if k == 1 then 0 elseif k % 5 < 3 then 1 else -1
		local row = if arm > 0 then math.ceil((k - 1) * 0.6) else math.ceil((k - 1) * 0.4)
		local drift = math.sin(now * 0.5 + k * 1.7) * 0.8
		local at = base
			* CFrame.new(
				arm * row * 5.2 + drift,
				math.sin(now * 0.7 + k * 2.3) * 0.7,
				row * 6.4 + drift
			)
		local beat = now * 2 * math.pi * 3.6 + k * 1.3
		pose(
			b,
			at * CFrame.new(0, -math.sin(beat) * 0.12, 0),
			NECK,
			math.sin(beat) * 0.62,
			math.sin(beat - 0.9) * 0.5
		)
	end
end

local function circle(now: number, eye: Vector3, up: boolean)
	local cx, cz = math.floor(eye.X / CELL), math.floor(eye.Z / CELL)
	local i = 0
	for dx = 0, 1 do
		for dz = 0, 1 do
			i += 1
			local a = cx + (if eye.X / CELL % 1 > 0.5 then dx else -dx)
			local c = cz + (if eye.Z / CELL % 1 > 0.5 then dz else -dz)
			local function pick(n: number): number
				return Rng.even(a, c, 50 + n)
			end
			local b = hawks[i]
			if not up or pick(1) < 0.3 then
				hide(b)
				continue
			end
			local wide = 55 + 60 * pick(2)
			local spin = now * 34 / wide * (if pick(3) < 0.5 then -1 else 1) + 6 * pick(4)
			local x = (a + 0.2 + 0.6 * pick(5)) * CELL + math.sin(now / 41) * 60
			local z = (c + 0.2 + 0.6 * pick(6)) * CELL + math.cos(now / 53) * 60
			local ground = County.load().height(x, z)
			local side = if pick(3) < 0.5 then -1 else 1
			local at = Vector3.new(x + math.cos(spin) * wide, 0, z + math.sin(spin) * wide)
				+ Vector3.new(0, ground + 130 + 60 * pick(7) + 14 * math.sin(now / 23), 0)
			local way = Vector3.new(-math.sin(spin), 0, math.cos(spin)) * side
			local base = CFrame.lookAlong(at, way) * CFrame.Angles(0, 0, -side * 0.32)
			-- Mostly still, held in a shallow V, with a few beats now and then
			local beats = if (now + 9 * pick(8)) % 17 < 1.6 then math.sin(now * 17) * 0.35 else 0
			pose(b, base, TAIL, 0.16 + beats, 0.05 + beats * 0.6 + math.sin(now * 1.3) * 0.02)
		end
	end
end

local since = 0
function Birds.step(dt: number)
	if not folder then
		return
	end
	since += dt
	if since < 1 / 40 then
		return
	end
	since = 0
	local clock = workspace:GetAttribute("Clock") or 12
	local rain = math.max(workspace:GetAttribute("Rain") or 0, workspace:GetAttribute("Fog") or 0)
	local now, eye = workspace:GetServerTimeNow() % 86400, workspace.CurrentCamera.CFrame.Position
	table.clear(parts)
	table.clear(frames)
	for i = 1, FLOCKS do
		flock(i, now, eye, clock > 6.3 and clock < 18.6 and rain < 0.4)
	end
	circle(now, eye, clock > 8.5 and clock < 17.5 and rain < 0.1)
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- For the test tools: where the nearest geese and hawk are
function Birds.near(): (Vector3?, Vector3?)
	local eye = workspace.CurrentCamera.CFrame.Position
	local best: Vector3?, close = nil, math.huge
	for _, f in flocks do
		local at = f.birds[1].body[1].Position
		if f.shown and (at - eye).Magnitude < close then
			best, close = at, (at - eye).Magnitude
		end
	end
	local other: Vector3?, least = nil, 3000
	for _, b in hawks do
		local at = b.body[1].Position
		if (at - eye).Magnitude < least then
			other, least = at, (at - eye).Magnitude
		end
	end
	return best, other
end

function Birds.start()
	folder = Instance.new("Folder")
	folder.Name = "Birds"
	folder.Parent = workspace
	for i = 1, FLOCKS do
		local birds = {}
		for k = 1, GEESE do
			birds[k] = goose()
		end
		flocks[i] = { birds = birds, shown = false }
	end
	for i = 1, 4 do
		hawks[i] = hawk()
	end
end

return Birds
