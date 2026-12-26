-- Studio only: builds Corbin County from src/shared/County. Works for about 20 seconds, then stops and says how far it got;
-- run it again until it answers "done". Set the attribute Restart on workspace.County to begin again.
-- The road meshes come separately, through tools/preview.py or an upload; see docs/map.md.
local SECONDS = 20
local STAGES = {
	"ground",
	"road floor",
	"junction floor",
	"buildings",
	"bridges",
	"roadside",
	"walls",
	"signs", -- plants are grown on each player's side by src/client/Plants.luau
}

local Storage = game:GetService("ServerStorage")
local terrain = workspace.Terrain
local M = Enum.Material
local floor, ceil, min, max, abs, sqrt, clamp =
	math.floor, math.ceil, math.min, math.max, math.abs, math.sqrt, math.clamp
local V, UP = Vector3.new, Vector3.yAxis
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local root = workspace:FindFirstChild("County")
if root and root:GetAttribute("Restart") then
	root:Destroy()
	root = nil
end
if not root then
	root = Instance.new("Folder")
	root.Name = "County"
	root:SetAttribute("Stage", 1)
	root:SetAttribute("Step", 1)
	root.Parent = workspace
	terrain:Clear()
	for material, colour in
		{
			Grass = rgb(92, 112, 56),
			LeafyGrass = rgb(118, 116, 66),
			Ground = rgb(108, 94, 74),
			Mud = rgb(112, 90, 66),
			Rock = rgb(112, 110, 104),
			Sand = rgb(166, 152, 122),
		}
	do
		terrain:SetMaterialColor(M[material], colour)
	end
	terrain.GrassLength = 0.22
	terrain.WaterColor = rgb(62, 78, 72)
	terrain.WaterTransparency = 0.35
	terrain.WaterReflectance = 0.6
	terrain.WaterWaveSize = 0.05
	terrain.WaterWaveSpeed = 6
end

-- A fresh copy, so edits to the map are picked up: Studio remembers the first result of a require
local copy = game:GetService("ReplicatedStorage").Shared.County:Clone()
copy.Parent = Storage
local County = require(copy)
local Junctions, Roads, Rng = require(copy.Junctions), require(copy.Roads), require(copy.Rng)
local Symbols = require(copy.Symbols)
local data = County.load()
local kinds = {}
for _, k in require(copy.Kinds) do
	kinds[k.id] = k
end

local function shelf(name: string): Folder
	local found = root:FindFirstChild(name)
	if not found then
		found = Instance.new("Folder")
		found.Name = name
		found.Parent = root
	end
	return found
end
local home = root -- where new parts go; each stage sets it
local function part(
	size: Vector3,
	cf: CFrame,
	material: Enum.Material,
	colour: Color3,
	shape: Enum.PartType?
): Part
	local p = Instance.new("Part")
	p.Shape = shape or Enum.PartType.Block
	p.Size, p.CFrame, p.Material, p.Color = size, cf, material, colour
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = home
	return p
end
local function solid(p: BasePart): BasePart
	p.CanCollide, p.CanQuery = true, true
	return p
end
-- Something long and thin from one point to another
local function bar(
	a: Vector3,
	b: Vector3,
	w: number,
	h: number,
	material: Enum.Material,
	colour: Color3
): Part
	return part(
		V(w, h, (b - a).Magnitude),
		CFrame.lookAt(
			(a + b) / 2,
			b,
			if abs(b.X - a.X) + abs(b.Z - a.Z) < 0.1 then Vector3.xAxis else UP
		),
		material,
		colour
	)
end
local function pole(
	foot: Vector3,
	tall: number,
	wide: number,
	material: Enum.Material,
	colour: Color3
): Part
	return part(
		V(tall, wide, wide),
		CFrame.new(foot + UP * tall / 2) * CFrame.Angles(0, 0, math.pi / 2),
		material,
		colour,
		Enum.PartType.Cylinder
	)
end

-- GROUND ------------------------------------------------------------------------------------------------------------
local TILE, HALF = 64, 4032
local across = HALF * 2 / TILE
local AIR = M.Air
local function ground(n: number)
	local x0, z0 = -HALF + ((n - 1) % across) * TILE, -HALF + ((n - 1) // across) * TILE
	local key = (x0 // TILE) * 8192 + z0 // TILE
	-- Only land near a road, plot or water needs a height for every 4-stud cell; the hills are worked out every 8 and filled in
	local fine = data.model.index.cells[key] ~= nil or data.model.sites[key] ~= nil
	local water = false
	for i = 0, 2 do
		for j = 0, 2 do
			water = water or data.water(x0 + i * 32, z0 + j * 32) ~= nil
		end
	end
	fine = fine or water
	local h: { { number } } = {}
	if fine then
		for i = 1, 17 do
			h[i] = table.create(17)
			for k = 1, 17 do
				h[i][k] = data.height(x0 + i * 4 - 2, z0 + k * 4 - 2)
			end
		end
	else
		local rough: { { number } } = {}
		for i = 0, 9 do
			rough[i] = {}
			for k = 0, 9 do
				rough[i][k] = data.height(x0 - 2 + i * 8, z0 - 2 + k * 8)
			end
		end
		for i = 1, 17 do
			h[i] = table.create(17)
			for k = 1, 17 do
				local a, b, f, g = i // 2, k // 2, (i % 2) / 2, (k % 2) / 2
				h[i][k] = (rough[a][b] * (1 - f) + rough[a + 1][b] * f) * (1 - g)
					+ (rough[a][b + 1] * (1 - f) + rough[a + 1][b + 1] * f) * g
			end
		end
	end
	local lo, hi = 1e9, -1e9
	local cover: { { Enum.Material } }, level: { { number } } = {}, {}
	for i = 1, 16 do
		cover[i], level[i] = table.create(16), table.create(16)
		for k = 1, 16 do
			local y = h[i][k]
			local x, z = x0 + i * 4 - 2, z0 + k * 4 - 2
			local lean = sqrt(((h[i + 1][k] - y) / 4) ^ 2 + ((h[i][k + 1] - y) / 4) ^ 2)
			cover[i][k] = M[data.material(x, z, y, lean)]
			local w = if water then data.water(x, z) or -1e9 else -1e9
			level[i][k] = w
			lo, hi = min(lo, y), max(hi, y, w)
		end
	end
	local y0, y1 = floor((lo - 18) / 4) * 4, ceil((hi + 2) / 4) * 4
	local ny = (y1 - y0) / 4
	local solids, amounts, wet = table.create(16), table.create(16), table.create(16)
	for i = 1, 16 do
		solids[i], amounts[i], wet[i] = table.create(ny), table.create(ny), table.create(ny)
		for j = 1, ny do
			local a, b, c = table.create(16), table.create(16), table.create(16)
			local base = y0 + (j - 1) * 4 + 2 -- the drawn surface sits half a cell above the fill
			for k = 1, 16 do
				local fill = clamp((h[i][k] - base) / 4, 0, 1)
				a[k] = if fill > 0 then cover[i][k] else AIR
				b[k] = fill
				c[k] = clamp((level[i][k] - base) / 4, 0, 1)
			end
			solids[i][j], amounts[i][j], wet[i][j] = a, b, c
		end
	end
	local region = Region3.new(V(x0, y0, z0), V(x0 + TILE, y1, z0 + TILE))
	if water then
		terrain:WriteVoxelChannels(
			region,
			4,
			{ SolidMaterial = solids, SolidOccupancy = amounts, LiquidOccupancy = wet }
		)
	else
		terrain:WriteVoxels(region, 4, solids, amounts)
	end
end

-- ROAD FLOOR: unseen slabs the wheels run on, since the drawn road is too detailed to drive on --------------------------
local THICK = 2
-- a, b: near end, left and right; c, d: far end, left and right
local spanned = false -- laying the floor of a bridge, with no ground under it
local function slab(a: Vector3, b: Vector3, c: Vector3, d: Vector3, surface: string, thick: number?)
	local ahead, right = (c + d - a - b) / 2, (b + d - a - c) / 2
	if ahead.Magnitude < 0.2 or right.Magnitude < 0.2 then
		return
	end
	local up = right:Cross(ahead).Unit
	local deep = thick or THICK
	local p = part(
		V(right.Magnitude, deep, ahead.Magnitude + 0.3),
		CFrame.fromMatrix((a + b + c + d) / 4 - up * deep / 2, right.Unit, up),
		M.SmoothPlastic,
		rgb(90, 90, 90)
	)
	p.Transparency, p.CastShadow = 1, false
	p.Name = surface
	p:SetAttribute("Surface", surface)
	p:SetAttribute("Span", spanned or nil)
	solid(p)
end
local NAMES = { asphalt = "Tarmac", gravel = "Gravel", concrete = "Concrete" }
local both = table.clone(data.roads)
table.move(data.drives, 1, #data.drives, #both + 1, both)
local mouths: { [any]: { any } } = {}
for _, list in { data.legs, data.mouths } do
	for _, leg in list do
		mouths[leg.major] = mouths[leg.major] or {}
		table.insert(mouths[leg.major], leg)
	end
end
local ends: { [any]: { a: number, b: number } } = {}
for _, r in both do
	ends[r] = { a = 0, b = r.len }
end
for _, list in { data.legs, data.mouths } do
	for _, leg in list do
		if leg.start then
			ends[leg.road].a = leg.trim - 1
		else
			ends[leg.road].b = leg.road.len - leg.trim + 1
		end
	end
end
local function roadFloor(n: number)
	home = shelf("Floor")
	local r = both[n]
	local a, b = ends[r].a, ends[r].b
	local count = max(1, ceil((b - a) / 16))
	local surface = NAMES[r.surface or Roads.class(r, (a + b) / 2).surface]
	local function spot(s: number, o: number, lift: number): Vector3
		local x, z = Roads.point(r, s, o)
		return V(x, Roads.surface(r, s, o) + lift, z)
	end
	for i = 1, count do
		local s, t = a + (b - a) * (i - 1) / count, a + (b - a) * i / count
		local mid = (s + t) / 2
		spanned = false
		for _, span in r.spans do
			spanned = spanned or t > span.a - 12 and s < span.b + 12
		end
		local walk = Roads.class(r, mid).walk > 0
		for side = -1, 1, 2 do
			local rim, pave = if side > 0 then r.rr else r.rl, if side > 0 then r.pr else r.pl
			local function strip(
				from: number,
				near: number,
				far: number,
				lift: number,
				name: string
			)
				local p, q, u, v =
					spot(s, side * from, lift),
					spot(s, side * near, lift),
					spot(t, side * from, lift),
					spot(t, side * far, lift)
				if side > 0 then
					slab(p, q, u, v, name)
				else
					slab(q, p, v, u, name)
				end
			end
			local med = Roads.read(r, r.med, mid)
			-- Where a ramp peels off, its tarmac starts away from its own middle
			local inner = max(
				if med > 6 and not spanned then med - 2 else 0, -- a bridge has no grass between its two sides
				-Roads.read(r, if side > 0 then r.rl else r.rr, mid)
			)
			local list = if walk then pave else rim
			if min(Roads.read(r, list, s), Roads.read(r, list, t)) > inner then
				strip(inner, Roads.read(r, list, s), Roads.read(r, list, t), 0, surface)
			end
			if walk then
				local open = false
				for _, leg in mouths[r] or {} do
					open = open or leg.tie.side == side and t > leg.lo - 2 and s < leg.hi + 2
				end
				if not open then
					strip(
						Roads.read(r, pave, mid),
						Roads.read(r, rim, s),
						Roads.read(r, rim, t),
						0.6,
						"Concrete"
					)
				end
			end
		end
	end
end
local joined = table.clone(data.legs)
table.move(data.mouths, 1, #data.mouths, #joined + 1, joined)
local function junctionFloor(n: number)
	home, spanned = shelf("Floor"), false
	if n > #joined then
		local site = data.sites[n - #joined]
		for _, pad in site.pads do
			local function at(u: number, v: number): Vector3
				return V(
					site.x + site.ux * u + site.vx * v,
					site.y + 0.13,
					site.z + site.uz * u + site.vz * v
				)
			end
			local a, b, c, d =
				at(pad.u0, pad.v0), at(pad.u1, pad.v0), at(pad.u0, pad.v1), at(pad.u1, pad.v1)
			if (b - a):Cross(c - a).Y > 0 then
				slab(a, b, c, d, NAMES[pad.surface])
			else
				slab(b, a, d, c, NAMES[pad.surface])
			end
		end
		return
	end
	local leg = joined[n]
	local surface = NAMES[leg.road.surface or Roads.class(
		leg.road,
		if leg.start then 0 else leg.road.len
	).surface]
	local function lay(a: Vector3, b: Vector3, c: Vector3, d: Vector3, name: string)
		local mid = (a + b + c + d) / 4
		-- Within the other road's own edges it is that road's surface, whatever joins it there
		local ms, mo = Roads.project(leg.major, mid.X, mid.Z)
		if name == surface and abs(mo) < leg.edge then
			name = NAMES[leg.major.surface or Roads.class(leg.major, ms).surface]
		end
		if data.height(mid.X, mid.Z) < mid.Y - 0.02 then -- where the bank rises the ground carries the wheel
			slab(a, b, c, d, name)
		end
	end
	local middle = leg.edge
	for _ = 1, 8 do
		local x, z = Junctions.point(leg, middle, 0)
		local _, mo = Roads.project(leg.major, x, z)
		middle += leg.edge - abs(mo)
	end
	local function half(t: number, right: boolean): number
		-- The rounded corner: width of the mouth t along the leg
		local wide = Junctions.half(leg, t, right)
		-- Starting from the middle along the other road's edge, which a slanting road meets early on one side, late on the other
		local pt, po = middle, 0
		for _, p in if right then leg.right else leg.left do
			local s, o = Roads.project(leg.road, p[1], p[2])
			local at = if leg.start then s else leg.road.len - s
			if (pt - t) * (at - t) <= 0 and at ~= pt then
				wide = max(wide, po + (abs(o) - po) * (t - pt) / (at - pt))
			end
			pt, po = at, abs(o)
		end
		return wide
	end
	local from, to = min(leg.edge, middle) - 1, leg.trim + 1
	for _, arc in { leg.right, leg.left } do
		for _, p in arc do
			local s = Roads.project(leg.road, p[1], p[2])
			from = min(from, (if leg.start then s else leg.road.len - s) - 1)
		end
	end
	local rows = max(1, ceil((to - from) / 8))
	local function spot(t: number, o: number): Vector3
		local x, z = Junctions.point(leg, t, o)
		return V(x, Junctions.height(leg, x, z), z)
	end
	-- A slab is a rectangle, so the flared corners get narrow strips of their own beside the straight middle
	local FINE = 4
	for i = 1, rows do
		local near, far = from + (to - from) * (i - 1) / rows, from + (to - from) * i / rows
		local l, r =
			min(half(near, false), half(far, false)), min(half(near, true), half(far, true))
		local wide = clamp(ceil((l + r) / 11), 2, 14)
		for k = 1, wide do
			local o, q = -l + (l + r) * (k - 1) / wide, -l + (l + r) * k / wide
			lay(spot(near, o), spot(near, q), spot(far, o), spot(far, q), surface)
		end
		for side = -1, 1, 2 do
			local base = if side > 0 then r else l
			for j = 1, FINE do
				local s, t = near + (far - near) * (j - 1) / FINE, near + (far - near) * j / FINE
				local out = max(half(s, side > 0), half(t, side > 0))
				local cuts = ceil((out - base) / 11)
				for k = 1, if out - base > 0.3 then cuts else 0 do
					local o = side * (base + (out - base) * (k - 1) / cuts)
					local q = side * (base + (out - base) * k / cuts)
					if side < 0 then
						o, q = q, o
					end
					lay(spot(s, o), spot(s, q), spot(t, o), spot(t, q), surface)
				end
			end
		end
	end
	-- The gravel or sidewalk round each corner, as models/county_roads.py draws it
	local other = if leg.start then 0 else leg.road.len
	local major, own = Roads.class(leg.major, leg.tie.s), Roads.class(leg.road, other)
	for side = -1, 1, 2 do
		local arc = if side > 0 then leg.right else leg.left
		for i = 1, #arc - 1 do
			local p, q = arc[i], arc[i + 1]
			local ax, az = q[1] - p[1], q[2] - p[2]
			local long = math.sqrt(ax * ax + az * az)
			if long < 0.05 then
				continue
			end
			local f = (i - 0.5) / (#arc - 1)
			f = f * f * (3 - 2 * f)
			local wide, lift, name = 0, 0, "Gravel"
			if major.walk > 0 and own.walk > 0 then
				wide, lift, name = major.walk + (own.walk - major.walk) * f, 0.53, "Concrete"
			elseif major.walk > 0 then
				wide, name = 10.6, "Concrete"
			else
				local from, to = max(major.gravel, 0.6), max(own.gravel, 0.6)
				wide, lift = from + (to - from) * f, -0.1
			end
			local nx, nz = -az / long * side, ax / long * side
			local function out(at: { number }, by: number): Vector3
				local x, z = at[1] + nx * by, at[2] + nz * by
				return V(x, Junctions.height(leg, at[1], at[2]) + lift, z)
			end
			-- A little under the tarmac where they meet level, so that no crack is left
			local inner = if lift > 0 then 0 else -0.6
			local a, b, c, d = out(p, inner), out(p, wide), out(q, inner), out(q, wide)
			if (b - a):Cross(c - a).Y > 0 then
				lay(a, b, c, d, name)
			else
				lay(b, a, d, c, name)
			end
		end
	end
end

-- BUILDINGS: plain blocks of the right size with a roof, windows and a door, standing in for the real models ---------------
local ROOFS = { rgb(74, 72, 72), rgb(92, 84, 78), rgb(66, 74, 70), rgb(104, 58, 48) }
local GLASS, TRIM = rgb(52, 60, 66), rgb(232, 230, 222)
local function building(n: number)
	home = shelf("Buildings")
	local site = data.sites[n]
	for i, b in site.buildings do
		local kind = kinds[b.kind]
		local model = Instance.new("Model")
		model.Name = b.kind
		model:SetAttribute("Site", site.id)
		model.Parent = home
		local keep = home
		home = model
		local roll = Rng.hash(floor(b.x), floor(b.z), 3)
		local roof = ROOFS[1 + floor(roll * #ROOFS)]
		local wall = rgb(kind.colour[1], kind.colour[2], kind.colour[3])
		-- Looking out of the front door
		local cf = CFrame.lookAt(V(b.x, b.y, b.z), V(b.x + b.fx, b.y, b.z + b.fz))
		if b.kind == "gas_canopy" then
			solid(part(V(b.w, 3, b.d), cf * CFrame.new(0, b.h - 1.5, 0), M.SmoothPlastic, wall))
			for x = -1, 1, 2 do
				solid(
					part(
						V(1.2, b.h - 3, 1.2),
						cf * CFrame.new(x * b.w * 0.3, (b.h - 3) / 2, 0),
						M.Metal,
						TRIM
					)
				)
				solid(
					part(
						V(3, 5.5, 2),
						cf * CFrame.new(x * b.w * 0.3, 2.75, b.d * 0.2),
						M.SmoothPlastic,
						rgb(180, 40, 36)
					)
				)
			end
		elseif b.kind == "water_tower" then
			local tank = b.h * 0.27
			for x = -1, 1, 2 do
				for z = -1, 1, 2 do
					solid(
						bar(
							cf * V(x * b.w * 0.46, -2, z * b.w * 0.46),
							cf * V(x * b.w * 0.36, b.h - tank, z * b.w * 0.36),
							1.3,
							1.3,
							M.Metal,
							wall
						)
					)
				end
			end
			part(
				V(tank, b.w, b.w),
				cf * CFrame.new(0, b.h - tank * 0.7, 0) * CFrame.Angles(0, 0, math.pi / 2),
				M.Metal,
				wall,
				Enum.PartType.Cylinder
			)
			part(
				V(b.w, b.w, b.w),
				cf * CFrame.new(0, b.h - tank * 0.3, 0),
				M.Metal,
				wall,
				Enum.PartType.Ball
			)
			solid(
				part(
					V(b.h - tank, 3, 3),
					cf * CFrame.new(0, (b.h - tank) / 2, 0) * CFrame.Angles(0, 0, math.pi / 2),
					M.Metal,
					wall,
					Enum.PartType.Cylinder
				)
			)
		elseif kind.roof == "round" and b.w < 24 then
			solid(
				part(
					V(b.h, b.w, b.w),
					cf * CFrame.new(0, b.h / 2 - 1, 0) * CFrame.Angles(0, 0, math.pi / 2),
					M.Concrete,
					wall,
					Enum.PartType.Cylinder
				)
			)
			part(
				V(b.w, b.w, b.w),
				cf * CFrame.new(0, b.h - 1, 0),
				M.Metal,
				rgb(170, 172, 174),
				Enum.PartType.Ball
			)
		else
			local tall = if b.kind == "church" then 44 else b.h -- the church's height counts its steeple
			local gable = kind.roof == "gable"
			local rise = if gable then min(tall * 0.42, b.w * 0.42) else 0
			local body = tall - rise
			solid(
				part(
					V(b.w, body + 2, b.d),
					cf * CFrame.new(0, body / 2 - 1, 0),
					if kind.colour[1] < 140 and kind.colour[2] > 60 then M.Brick else M.WoodPlanks,
					wall
				)
			)
			if gable then
				for side = -1, 1, 2 do
					-- Two wedges back to back make the gable; thin slabs over them the eaves
					local wedge = Instance.new("WedgePart")
					wedge.Size = V(b.d, rise, b.w / 2)
					wedge.CFrame = cf
						* CFrame.new(side * b.w / 4, body + rise / 2, 0)
						* CFrame.Angles(0, -side * math.pi / 2, 0)
					wedge.Material, wedge.Color, wedge.Anchored = M.WoodPlanks, wall, true
					wedge.Parent = home
					local a, c =
						cf * V(0, tall + 0.3, 0),
						cf * V(side * (b.w / 2 + 1.4), body - rise * 2.8 / b.w + 0.3, 0)
					local slope = CFrame.lookAt((a + c) / 2, c, cf.LookVector)
					part(V(0.6, b.d + 2.6, (a - c).Magnitude), slope, M.Slate, roof)
				end
			else
				part(
					V(b.w + 0.8, 1.6, b.d + 0.8),
					cf * CFrame.new(0, tall - 0.4, 0),
					M.Concrete,
					roof
				)
			end
			part(
				V(4, 7.6, 0.3),
				cf * CFrame.new(if b.w > 60 then 0 else -b.w * 0.12, 3.8, -b.d / 2),
				M.Wood,
				rgb(70, 62, 54)
			)
			local floors = clamp(floor(body / 11), 1, 4)
			if b.kind ~= "barn" and b.kind ~= "salt_shed" and b.kind ~= "machine_shed" then
				local cols = clamp(floor(b.w / 11), 2, 12)
				for level = 1, floors do
					for c = 1, cols do
						local x = (c - 0.5) / cols * b.w - b.w / 2
						for face = -1, 1, 2 do
							if
								level > 1
								or face > 0
								or abs(x + (if b.w > 60 then 0 else b.w * 0.12)) > 4
							then
								part(
									V(3.6, 5.2, 0.24),
									cf
										* CFrame.new(
											x,
											(level - 0.5) * body / floors + 0.6,
											face * b.d / 2
										),
									M.Glass,
									GLASS
								)
							end
						end
					end
				end
			end
			if b.kind == "church" then
				local top = 58
				local front = cf * CFrame.new(0, 0, -b.d / 2 + 4)
				solid(part(V(13, top, 13), front * CFrame.new(0, top / 2, 0), M.WoodPlanks, wall))
				for k = 0, 5 do
					local step = (b.h - top) / 6
					part(
						V(10 - k * 1.8, step, 10 - k * 1.8),
						front * CFrame.new(0, top + (k + 0.5) * step, 0),
						M.WoodPlanks,
						wall
					)
				end
			end
		end
		home = keep
		if i == 1 then
			model:SetAttribute("Address", site.address)
		end
	end
end

-- BRIDGES AND THE DAM ------------------------------------------------------------------------------------------------
local STEEL, GREEN_STEEL, CONCRETE = rgb(108, 110, 108), rgb(74, 98, 84), rgb(166, 162, 152)
local bridges = {}
for _, r in data.roads do
	for _, span in r.spans do
		table.insert(bridges, { road = r, span = span })
	end
end
local function bridge(n: number)
	home = shelf("Bridges")
	local item = bridges[n]
	if not item then
		for _, s in County.scenery().structures do
			if s.kind == "dam" then
				local cf = CFrame.lookAt(V(s.x, s.y, s.z), V(s.x + s.hx, s.y, s.z + s.hz))
				solid(part(V(s.w, s.h, s.d), cf * CFrame.new(0, -s.h / 2, 0), M.Concrete, CONCRETE))
				for side = -1, 1, 2 do
					solid(
						part(
							V(9, s.h + 6, s.d + 8),
							cf * CFrame.new(side * s.w / 2, -s.h / 2 + 3, 0),
							M.Concrete,
							CONCRETE
						)
					)
				end
				-- White water down the face
				local spill = part(
					V(s.w - 10, s.h, 0.6),
					cf * CFrame.new(0, -s.h / 2, s.d / 2 + 0.6) * CFrame.Angles(0.12, 0, 0),
					M.Glass,
					rgb(214, 224, 224)
				)
				spill.Transparency = 0.35
			end
		end
		return
	end
	local r, span = item.road, item.span
	local kind = span.kind
	local count = max(4, floor((span.b - span.a) / 14 + 0.5))
	local function at(i: number, o: number, up: number): Vector3
		local s = span.a + (span.b - span.a) * i / count
		local x, z = Roads.point(r, s, o)
		return V(x, Roads.surface(r, s, o) + up, z)
	end
	for i = 0, count - 1 do
		local s = span.a + (span.b - span.a) * (i + 0.5) / count
		local left, right = Roads.read(r, r.rl, s) + 1, Roads.read(r, r.rr, s) + 1
		local a, b, c, d =
			at(i, -left, -0.5), at(i, right, -0.5), at(i + 1, -left, -0.5), at(i + 1, right, -0.5)
		-- Deck and the beams under it
		local ahead, over = (c + d - a - b) / 2, (b + d - a - c) / 2
		local up = over:Cross(ahead).Unit
		local mid = (a + b + c + d) / 4
		part(
			V(over.Magnitude, 1, ahead.Magnitude + 0.1),
			CFrame.fromMatrix(mid - up * 0.5, over.Unit, up),
			M.Concrete,
			CONCRETE
		)
		for _, o in { -left + 2.5, -left / 3, right / 3, right - 2.5 } do
			bar(at(i, o, -2.4), at(i + 1, o, -2.4), 0.9, 2.2, M.Metal, STEEL)
		end
		for side = -1, 1, 2 do
			local o = side * (if side < 0 then left else right)
			if kind == "truss" then
				local tall, w = 19, 1
				local far = o + side * 0.8
				bar(at(i, far, 0.2), at(i + 1, far, 0.2), w, 1.4, M.Metal, GREEN_STEEL)
				if i > 0 and i < count - 1 then
					bar(at(i, far, tall), at(i + 1, far, tall), w, 1.2, M.Metal, GREEN_STEEL)
				end
				if i > 0 then
					bar(at(i, far, 0), at(i, far, tall), 0.7, 0.7, M.Metal, GREEN_STEEL)
				end
				if i < count / 2 then
					bar(at(i, far, 0), at(i + 1, far, tall), 0.6, 0.6, M.Metal, GREEN_STEEL)
				else
					bar(
						at(i, far, tall * (if i == count then 0 else 1)),
						at(i + 1, far, 0),
						0.6,
						0.6,
						M.Metal,
						GREEN_STEEL
					)
				end
				solid(bar(at(i, o, 2), at(i + 1, o, 2), 0.4, 1.1, M.Metal, STEEL))
			elseif kind == "covered" then
				solid(
					bar(at(i, o, 7.5), at(i + 1, o, 7.5), 0.8, 15, M.WoodPlanks, rgb(128, 44, 36))
				)
			else
				solid(bar(at(i, o, 1.6), at(i + 1, o, 1.6), 1.2, 3.4, M.Concrete, CONCRETE))
			end
		end
		if kind == "truss" and i > 0 then
			bar(at(i, -left - 0.8, 19), at(i, right + 0.8, 19), 0.6, 0.9, M.Metal, GREEN_STEEL)
		elseif kind == "covered" then
			for side = -1, 1, 2 do
				local o = side * (if side < 0 then left else right)
				local e, f =
					(at(i, o + side * 2, 14.2) + at(i + 1, o + side * 2, 14.2)) / 2,
					(at(i, (right - left) / 2, 22) + at(i + 1, (right - left) / 2, 22)) / 2
				part(
					V(0.6, ahead.Magnitude + 0.2, (e - f).Magnitude),
					CFrame.lookAt((e + f) / 2, f, ahead.Unit),
					M.Slate,
					ROOFS[1]
				)
			end
			bar(at(i, -left, 14.6), at(i, right, 14.6), 0.8, 1, M.Wood, rgb(96, 74, 54))
		end
	end
	-- Supports down to the ground: at both banks, and either side of the middle over a road
	for _, f in if span.over == "river" then { 0.02, 0.98 } else { 0.06, 0.94 } do
		local i = count * f
		local s = span.a + (span.b - span.a) * f
		local left, right = Roads.read(r, r.rl, s), Roads.read(r, r.rr, s)
		local a, b = at(i, -left, -3.6), at(i, right, -3.6)
		local foot = min(data.height(a.X, a.Z), data.height(b.X, b.Z)) - 4
		local low = min(a.Y, b.Y)
		if low - foot > 1 then
			local mid = (a + b) / 2
			solid(
				part(
					V((a - b).Magnitude, low - foot, 4),
					CFrame.lookAt(V(mid.X, (low + foot) / 2, mid.Z), V(b.X, (low + foot) / 2, b.Z))
						* CFrame.Angles(0, math.pi / 2, 0),
					M.Concrete,
					CONCRETE
				)
			)
		end
	end
end

-- ROADSIDE: poles and wires, lamps, rails, mailboxes, culverts, rocks, bales, road ends -------------------------------------
local WOOD, WIRE = rgb(92, 76, 62), rgb(28, 28, 30)
local function wire(a: Vector3, b: Vector3, from: BasePart, to: BasePart)
	local sag = min(6, (b - a).Magnitude ^ 2 / 4600)
	-- A bezier curve hangs three quarters as low as its handles
	local p, q = a:Lerp(b, 1 / 3) - UP * sag * 4 / 3, a:Lerp(b, 2 / 3) - UP * sag * 4 / 3
	local first, second = Instance.new("Attachment"), Instance.new("Attachment")
	first.Parent, second.Parent = from, to
	first.WorldCFrame = CFrame.lookAt(a, p) * CFrame.Angles(0, math.pi / 2, 0)
	second.WorldCFrame = CFrame.lookAt(b, b + (b - q)) * CFrame.Angles(0, math.pi / 2, 0)
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = first, second
	beam.CurveSize0, beam.CurveSize1 = (p - a).Magnitude, (b - q).Magnitude
	beam.Width0, beam.Width1, beam.Segments = 0.1, 0.1, 12
	beam.FaceCamera, beam.LightInfluence = true, 1
	beam.Color, beam.Transparency = ColorSequence.new(WIRE), NumberSequence.new(0)
	beam.Parent = from
end
local roadside = {
	function()
		home = shelf("Poles")
		local last, line, arm = nil, nil, nil
		for i, p in County.scenery().poles do
			local y = data.height(p.x, p.z)
			local lean = (Rng.hash(i, 1, 5) - 0.5) * 0.05
			local cf = CFrame.lookAt(V(p.x, y, p.z), V(p.x + p.hx, y, p.z + p.hz))
				* CFrame.Angles(0, 0, lean)
			solid(
				part(
					V(37, 1.05, 1.05),
					cf * CFrame.new(0, 15.5, 0) * CFrame.Angles(0, 0, math.pi / 2),
					M.Wood,
					WOOD,
					Enum.PartType.Cylinder
				)
			)
			local cross = part(V(8.5, 0.42, 0.34), cf * CFrame.new(0, 31.6, 0), M.Wood, WOOD)
			local tips = {}
			for k, o in { -3.7, 0.9, 3.7 } do
				part(
					V(0.55, 0.32, 0.32),
					cf * CFrame.new(o, 32.1, 0) * CFrame.Angles(0, 0, math.pi / 2),
					M.Glass,
					rgb(120, 140, 135),
					Enum.PartType.Cylinder
				)
				tips[k] = cf * V(o, 32.4, 0)
			end
			if last and line == p.line and (last[2] - tips[2]).Magnitude < 260 then
				for k, tip in tips do
					wire(last[k], tip, arm, cross)
				end
			end
			last, line, arm = tips, p.line, cross
			if p.lamp then
				bar(cf * V(0, 24, 0), cf * V(5, 25.5, 0), 0.25, 0.25, M.Metal, STEEL)
				local head =
					part(V(1.8, 0.6, 1), cf * CFrame.new(5.6, 25.4, 0), M.Glass, rgb(236, 226, 196))
				head.Name = "StreetLamp"
				head:AddTag("StreetLamp")
			end
		end
	end,
	function()
		home = shelf("Lamps")
		for _, p in County.scenery().lamps do
			local foot = V(p.x, data.height(p.x, p.z), p.z)
			solid(pole(foot, 13, 0.55, M.Metal, rgb(36, 44, 40)))
			part(
				V(1.4, 1.4, 1.4),
				CFrame.new(foot + UP * 1),
				M.Metal,
				rgb(36, 44, 40),
				Enum.PartType.Cylinder
			)
			local head = part(
				V(1.9, 1.9, 1.9),
				CFrame.new(foot + UP * 13.8),
				M.Glass,
				rgb(240, 232, 206),
				Enum.PartType.Ball
			)
			head.Name = "StreetLamp"
			head:AddTag("StreetLamp")
		end
	end,
	function()
		home = shelf("Floor")
		for _, rail in County.scenery().rails do
			local r = data.byId[rail.road]
			local edge = if rail.side > 0 then r.pr else r.pl
			local steps = ceil((rail.b - rail.a) / 24)
			local last = nil
			for i = 0, steps do
				local s = rail.a + (rail.b - rail.a) * i / steps
				local o = rail.side * (Roads.read(r, edge, s) + 2.7)
				local x, z = Roads.point(r, s, o)
				local now = V(x, Roads.surface(r, s, o) + 1.4, z)
				if last then
					local p = solid(bar(last, now, 0.5, 2.8, M.Metal, STEEL))
					p.Transparency, p.CastShadow, p.Name = 1, false, "Rail"
				end
				last = now
			end
		end
	end,
	function()
		home = shelf("Mailboxes")
		for _, p in County.scenery().mailboxes do
			local y = data.height(p.x, p.z)
			local cf = CFrame.lookAt(V(p.x, y, p.z), V(p.x + p.hx, y, p.z + p.hz))
				* CFrame.Angles(0, 0, p.lean)
			part(V(0.36, 4.6, 0.36), cf * CFrame.new(0, 1.7, 0), M.Wood, rgb(128, 116, 102))
			local box = part(
				V(0.8, 0.6, 1.9),
				cf * CFrame.new(0, 4, 0),
				M.Metal,
				if Rng.hash(floor(p.x), floor(p.z), 6) < 0.6
					then rgb(176, 178, 180)
					else rgb(34, 36, 38)
			)
			box.Name = "Mailbox_" .. p.site
			-- The rounded top, a lip where the door closes, and its little handle
			for _, piece in { V(1.9, 0.8, 0.8), V(0.07, 0.86, 0.86) } do
				local far = if piece.X < 1 then -0.94 else 0
				part(
					piece,
					cf * CFrame.new(0, 4.3, far) * CFrame.Angles(0, math.pi / 2, 0),
					M.Metal,
					box.Color,
					Enum.PartType.Cylinder
				)
			end
			part(V(0.86, 0.6, 0.07), cf * CFrame.new(0, 4, -0.94), M.Metal, box.Color)
			part(V(0.12, 0.18, 0.1), cf * CFrame.new(0, 4.6, -1), M.Metal, box.Color)
			part(
				V(0.06, 0.7, 0.16),
				cf * CFrame.new(0.44, 4.6, 0.3),
				M.SmoothPlastic,
				rgb(188, 36, 30)
			)
		end
	end,
	function()
		home = shelf("Culverts")
		for _, p in County.scenery().culverts do
			for side = -1, 1, 2 do
				local x, z = p.x + p.hx * side * p.len / 2, p.z + p.hz * side * p.len / 2
				local y = data.height(x, z) + p.r * 0.1 -- half silted up, as old ones are; higher they float
				local cf = CFrame.lookAt(V(x, y, z), V(x + p.hx, y, z + p.hz))
					* CFrame.Angles(0, math.pi / 2, 0)
				part(
					V(3, p.r * 2, p.r * 2),
					cf,
					M.CorrodedMetal,
					rgb(140, 138, 134),
					Enum.PartType.Cylinder
				)
				part(
					V(3.1, p.r * 1.7, p.r * 1.7),
					cf,
					M.SmoothPlastic,
					rgb(16, 16, 16),
					Enum.PartType.Cylinder
				)
			end
		end
	end,
	function()
		home = shelf("Bales")
		local all = County.scenery()
		for _, p in all.bales do
			local y = data.height(p.x, p.z)
			solid(
				part(
					V(5, p.tall, p.tall),
					CFrame.new(p.x, y + p.tall / 2 - 0.3, p.z) * CFrame.Angles(0, p.turn, 0),
					M.Grass,
					rgb(186, 164, 104),
					Enum.PartType.Cylinder
				)
			)
		end
		-- Ledges and boulders are part of the ground
		for _, p in all.rocks do
			local y = data.height(p.x, p.z)
			local cf = CFrame.new(p.x, y + p.tall * 0.1, p.z) * CFrame.Angles(0.1, -p.turn, 0.14)
			terrain:FillBlock(cf, V(p.tall * 2.6, p.tall, p.tall * 1.3), M.Rock)
		end
	end,
	function()
		-- Concrete blocks across both ends of Route 412
		home = shelf("Barriers")
		local r = data.byId.r412
		for _, s in { 80, r.len - 80 } do
			for o = -20, 20, 8 do
				local x, z, hx, hz = Roads.at(r, s)
				x, z = Roads.point(r, s, o)
				local cf = CFrame.lookAt(
					V(x, Roads.surface(r, s, o), z),
					V(x + hx, Roads.surface(r, s, o), z + hz)
				)
				solid(part(V(7.8, 1.2, 2.2), cf * CFrame.new(0, 0.6, 0), M.Concrete, CONCRETE))
				solid(part(V(7.8, 2.4, 0.9), cf * CFrame.new(0, 2.2, 0), M.Concrete, CONCRETE))
			end
		end
	end,
}

-- STONE WALLS AND FENCES -----------------------------------------------------------------------------------------------
local function wall(n: number)
	home = shelf("Walls")
	local line = County.scenery().lines[n]
	local last = nil
	for i, p in line.points do
		local y = data.height(p[1], p[2])
		local roll = Rng.hash(floor(p[1] * 3), floor(p[2] * 3), 7)
		if line.kind == "wall" then
			local top = V(p[1], y + 1.3 + roll * 0.7, p[2])
			if last then
				local stone = 104 + roll * 30
				solid(
					part(
						V(2 + roll, 3.4, (top - last).Magnitude + 0.8),
						CFrame.lookAt((top + last) / 2 - UP * 0.6, top)
							* CFrame.Angles(0, 0, (roll - 0.5) * 0.12),
						M.Cobblestone,
						rgb(stone, stone - 2, stone - 8)
					)
				)
			end
			last = top
		else
			local top = V(p[1], y + 3.6, p[2])
			part(
				V(0.5, 4.8, 0.5),
				CFrame.new(top - UP * 1.9) * CFrame.Angles((roll - 0.5) * 0.1, i, 0),
				M.Wood,
				rgb(122, 110, 96)
			)
			if last then
				for _, dy in { 0.3, 1.9 } do
					bar(last - UP * dy, top - UP * dy, 0.06, 0.06, M.Metal, rgb(110, 106, 100)).CastShadow =
						false
				end
			end
			last = top
		end
	end
end

-- SIGNS -----------------------------------------------------------------------------------------------------------------
local LOOKS = {
	stop = { rgb(176, 26, 30), rgb(250, 250, 250) },
	donotenter = { rgb(176, 26, 30), rgb(250, 250, 250) },
	speed = { rgb(244, 244, 240), rgb(20, 20, 20) },
	oneway = { rgb(20, 20, 20), rgb(250, 250, 250) },
	route = { rgb(244, 244, 240), rgb(20, 20, 20) },
	warning = { rgb(246, 190, 28), rgb(20, 20, 20) },
	school = { rgb(196, 222, 44), rgb(20, 20, 20) },
	chevron = { rgb(246, 190, 28), rgb(20, 20, 20) },
	marker = { rgb(246, 190, 28), rgb(20, 20, 20) },
	closed = { rgb(240, 120, 30), rgb(20, 20, 20) },
	welcome = { rgb(40, 66, 50), rgb(236, 220, 170) },
}
local ALUMINIUM = rgb(158, 162, 166)
local GUIDE = { rgb(16, 92, 62), rgb(250, 250, 250) }
local function sign(n: number)
	home = shelf("Signs")
	local s = County.signs()[n]
	local model = Instance.new("Model")
	model.Name = s.id
	model:SetAttribute("Kind", s.kind)
	model:SetAttribute("Text", s.text)
	model.Parent = home
	home = model
	local cf = CFrame.lookAt(V(s.x, s.y, s.z), V(s.x + s.fx, s.y, s.z + s.fz))
		* CFrame.new(0, s.up, 0)
	local look = LOOKS[s.kind] or GUIDE
	local foot = s.up + 1.5
	if s.w > 6 then
		for side = -1, 1, 2 do
			solid(
				part(
					V(0.4, foot, 0.4),
					cf * CFrame.new(side * s.w * 0.36, -foot / 2, 0.35),
					M.Metal,
					STEEL
				)
			)
		end
	else
		solid(part(V(0.2, foot, 0.2), cf * CFrame.new(0, -foot / 2, 0.2), M.Metal, STEEL))
	end
	if s.kind == "signal" then
		solid(part(V(s.w, s.h, 1), cf, M.Metal, rgb(30, 34, 30)))
		for i, name in { "Red", "Yellow", "Green" } do
			local colour = ({ rgb(120, 24, 20), rgb(130, 96, 20), rgb(24, 100, 60) })[i]
			local lamp = part(
				V(0.2, 0.9, 0.9),
				cf * CFrame.new(0, (2 - i) * 1.2, -0.55) * CFrame.Angles(0, math.pi / 2, 0),
				M.Glass,
				colour,
				Enum.PartType.Cylinder
			)
			lamp.Name = name
			lamp:AddTag("Signal")
			lamp:SetAttribute("Major", County.load().byId[s.road].control ~= "signal")
		end
		return
	end
	if s.kind == "stop" then
		for k = 0, 3 do
			part(
				V(s.w * 0.99, s.w * 0.41, 0.05),
				cf * CFrame.new(0, 0, 0.05) * CFrame.Angles(0, 0, k * math.pi / 4),
				M.Metal,
				ALUMINIUM
			)
		end
		-- Four crossed plates make the eight sides, and four a little smaller leave a white rim
		for k = 0, 3 do
			part(
				V(s.w, s.w * 0.414, 0.08),
				cf * CFrame.Angles(0, 0, k * math.pi / 4),
				M.SmoothPlastic,
				look[2]
			)
			part(
				V(s.w * 0.94, s.w * 0.94 * 0.414, 0.08),
				cf * CFrame.new(0, 0, -0.02) * CFrame.Angles(0, 0, k * math.pi / 4),
				M.SmoothPlastic,
				look[1]
			)
		end
	else
		-- Bare aluminium behind, colour only in front
		local function plate(w: number, h: number, y: number, turn: number)
			local at, by = cf * CFrame.new(0, y, 0), CFrame.Angles(0, 0, turn)
			part(V(w, h, 0.07), at * CFrame.new(0, 0, 0.02) * by, M.Metal, ALUMINIUM)
			local p =
				part(V(w, h, 0.02), at * CFrame.new(0, 0, -0.025) * by, M.SmoothPlastic, look[1])
			p.Name = "Plate"
		end
		if s.kind == "school" then
			-- Five sides: a square on its corner for the roof, half a square under it
			plate(s.w * 0.7071, s.w * 0.7071, 0, math.pi / 4)
			plate(s.w, s.h / 2, -s.h / 4, 0)
		else
			plate(s.w, s.h, 0, if s.kind == "warning" then math.pi / 4 else 0)
		end
	end
	local over = if s.kind == "warning" then Symbols.OVER else 1
	local face = part(
		V(s.w * over, s.h * over, 0.05),
		cf * CFrame.new(0, 0, -0.06),
		M.SmoothPlastic,
		look[1]
	)
	face.Name, face.Transparency = "Face", 1
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud, gui.LightInfluence, gui.MaxDistance = 60, 1, 420
	gui.ClipsDescendants = true
	gui.Parent = face
	if Symbols.draw(gui, s.kind, s.text, look[2]) then
		return
	end
	local text = Instance.new("TextLabel")
	text.Size, text.Position, text.AnchorPoint =
		UDim2.fromScale(0.82, 0.78), UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5)
	text.BackgroundTransparency, text.TextColor3, text.TextScaled = 1, look[2], true
	text.Font = if s.kind == "welcome" then Enum.Font.Garamond else Enum.Font.GothamBold
	text.Text = s.text
	text.Parent = gui
end

local jobs: { { count: () -> number, run: (n: number) -> () } } = {
	{
		count = function()
			return across * across
		end,
		run = ground,
	},
	{
		count = function()
			return #both
		end,
		run = roadFloor,
	},
	{
		count = function()
			return #joined + #data.sites
		end,
		run = junctionFloor,
	},
	{
		count = function()
			return #data.sites
		end,
		run = building,
	},
	{
		count = function()
			return #bridges + 1
		end,
		run = bridge,
	},
	{
		count = function()
			return #roadside
		end,
		run = function(n)
			roadside[n]()
		end,
	},
	{
		count = function()
			return #County.scenery().lines
		end,
		run = wall,
	},
	{
		count = function()
			return #County.signs()
		end,
		run = sign,
	},
}
local started, slice = os.clock(), os.clock()
local answer = nil
while not answer do
	local stage, step = root:GetAttribute("Stage"), root:GetAttribute("Step")
	-- "Only" repaints one stage of a finished county and leaves the rest alone
	local only = root:GetAttribute("Only")
	if only and stage ~= only then
		root:SetAttribute("Only", nil)
		root:SetAttribute("Stage", #STAGES + 1)
		stage = #STAGES + 1
	end
	local job = jobs[stage]
	if not job then
		answer = ("done: %d parts and other objects"):format(#root:GetDescendants())
		break
	end
	local count = job.count()
	while step <= count and os.clock() - started < SECONDS do
		job.run(step)
		step += 1
		root:SetAttribute("Step", step)
		if os.clock() - slice > 0.2 then
			task.wait()
			slice = os.clock()
		end
	end
	if step > count then
		root:SetAttribute("Stage", stage + 1)
		root:SetAttribute("Step", 1)
	else
		answer = ("%s %d of %d (part %d of %d): run again"):format(
			STAGES[stage],
			step - 1,
			count,
			stage,
			#STAGES
		)
	end
end
copy:Destroy()
return answer
