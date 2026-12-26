--!strict
--!native
--!optimize 2
-- The finished ground: the natural land, levelled for plots, then cut and filled for every road and driveway.
local Classes = require(script.Parent.Classes)
local Junctions = require(script.Parent.Junctions)
local Land = require(script.Parent.Land)
local Roads = require(script.Parent.Roads)
local Sites = require(script.Parent.Sites)

local Terrain = {}

Terrain.GAP = 1 -- ground this far below the road surface
local CUT, FILL = 0.55, 0.42 -- slope of the banks above and below a road
local CELL = 64
local max, min, clamp, sqrt = math.max, math.min, math.clamp, math.sqrt

-- A clear triangle, with the waiting driver's place on the road being joined (station and offset),
-- the road height there, and how far they look.
type Watch = {
	zone: Junctions.Zone,
	major: Roads.Road,
	y: number,
	s: number,
	off: number,
	far: number,
}
type Mouth = { leg: Junctions.Leg, area: Junctions.Zone }
export type Model = {
	index: Roads.Index,
	sites: { [number]: { Sites.Site } },
	zones: { [number]: { Watch } },
	mouths: { [number]: { Mouth } }, -- the tarmac of each junction, corners included
}

function Terrain.model(index: Roads.Index, sites: { Sites.Site }, legs: { Junctions.Leg }): Model
	local plots: { [number]: { Sites.Site } } = {}
	for _, site in sites do
		local x0, x1, z0, z1 = 1e9, -1e9, 1e9, -1e9
		for _, c in { { site.u0, 0 }, { site.u1, 0 }, { site.u0, site.v1 }, { site.u1, site.v1 } } do
			local x, z = Sites.at(site, c[1], c[2])
			x0, x1, z0, z1 = min(x0, x), max(x1, x), min(z0, z), max(z1, z)
		end
		for a = (x0 - 50) // CELL, (x1 + 50) // CELL do
			for b = (z0 - 50) // CELL, (z1 + 50) // CELL do
				local key = a * 8192 + b
				plots[key] = plots[key] or {}
				table.insert(plots[key], site)
			end
		end
	end
	local zones: { [number]: { Watch } } = {}
	for _, leg in legs do
		local area = leg.zone
		if area then
			local es, eo = Roads.project(leg.major, area.eye[1], area.eye[2])
			local item = {
				zone = area,
				major = leg.major,
				y = Junctions.height(leg, area.eye[1], area.eye[2]),
				s = es,
				off = math.abs(eo),
				far = Classes.sightDistance(Roads.part(leg.major, es).limit),
			}
			local seen: { [number]: boolean } = {}
			for i = 1, #area.x do
				for a = area.x[i] // CELL - 1, area.x[i] // CELL + 1 do
					for b = area.z[i] // CELL - 1, area.z[i] // CELL + 1 do
						local key = a * 8192 + b
						if not seen[key] then
							seen[key] = true
							zones[key] = zones[key] or {}
							table.insert(zones[key], item)
						end
					end
				end
			end
		end
	end
	local mouths: { [number]: { Mouth } } = {}
	for _, leg in legs do
		local xs, zs = {}, {}
		for _, p in leg.right do
			table.insert(xs, p[1])
			table.insert(zs, p[2])
		end
		for i = #leg.left, 1, -1 do
			table.insert(xs, leg.left[i][1])
			table.insert(zs, leg.left[i][2])
		end
		local item = { leg = leg, area = { x = xs, z = zs, road = leg.road.id, eye = {} } }
		for a = (min(unpack(xs)) - 6) // CELL, (max(unpack(xs)) + 6) // CELL do
			for b = (min(unpack(zs)) - 6) // CELL, (max(unpack(zs)) + 6) // CELL do
				local key = a * 8192 + b
				mouths[key] = mouths[key] or {}
				table.insert(mouths[key], item)
			end
		end
	end
	return { index = index, sites = plots, zones = zones, mouths = mouths }
end

-- How far into a bridge a station is, or nil when the road is on the ground there.
local function onSpan(r: Roads.Road, s: number): number?
	for _, span in r.spans do
		if s > span.a and s < span.b then
			return min(s - span.a, span.b - s)
		end
	end
	return nil
end
Terrain.onSpan = onSpan

-- Distance past the outer edge of a road: negative on it.
local function past(hit: Roads.Hit): number
	return Roads.past(hit.road, hit.s, hit.o, hit.d)
end
Terrain.past = past
-- The road a spot lies on, if any: its id
function Terrain.road(index: any, x: number, z: number): string?
	local best, least = nil :: string?, 1
	for _, hit in Roads.near(index, x, z) do
		local d = past(hit)
		if d < least then
			best, least = hit.road.id, d
		end
	end
	return best
end

function Terrain.height(model: Model, x: number, z: number): number
	local h = Land.natural(x, z)
	local key = (x // CELL) * 8192 + z // CELL
	for _, site in (model.sites[key] or {}) :: { Sites.Site } do
		if site.flat then
			local u, v = Sites.locate(site, x, z)
			local du, dv = max(site.u0 - u, u - site.u1, 0), max(-v, v - site.v1, 0)
			local d = sqrt(du * du + dv * dv)
			if d < 60 then
				local top = site.y - 0.15
				if d == 0 then
					h = top
					for _, pad in site.pads do
						if
							u > pad.u0 + 1
							and u < pad.u1 - 1
							and v > pad.v0 + 1
							and v < pad.v1 - 1
						then
							h = site.y - Terrain.GAP
						end
					end
				else
					h = clamp(h, top - d * 0.4, top + d * 0.5)
				end
			end
		end
	end
	local hits = Roads.near(model.index, x, z)
	if #hits == 0 then
		return h
	end
	-- Far roads first, so the nearest has the last word
	local order = table.create(#hits)
	for i, hit in hits do
		order[i] = { hit = hit, d = past(hit), span = onSpan(hit.road, hit.s) }
	end
	if #order > 1 then
		table.sort(order, function(a, b)
			return (if a.span then 1000 else a.d) > (if b.span then 1000 else b.d)
		end)
	end
	local cap = 1e9
	for _, item in order do
		local hit, d, span = item.hit, item.d, item.span
		local r = hit.road
		local side = if hit.o >= 0 then 1 else -1
		if span then
			local deck = Roads.read(r, r.y, hit.s) - 3
			h = max(h, deck - (max(d, 0) + span) * 0.6)
			if d < 6 then
				h = min(h, deck - 1 - min(span, 6) * 0.4)
			end
		elseif d <= 0 then
			local middle = Roads.read(r, r.med, hit.s) - 3 -- the grass strip of the bypass
			local under = Roads.surface(r, hit.s, hit.o)
				- (if hit.d < middle then 0.55 else Terrain.GAP)
			h = under
			cap = min(cap, under)
		else
			local rim = Roads.read(r, if side > 0 then r.rr else r.rl, hit.s)
			local edge = Roads.surface(r, hit.s, side * rim)
			local ditch = if r.drive then 0 else Roads.class(r, hit.s).ditch
			local lo, hi
			if ditch > 0 then
				local base = edge - Terrain.GAP
				if d < 10 then
					hi = base - ditch * Land.smooth(0, 7, d)
				else
					hi = base - ditch + (d - 10) * CUT
				end
				lo = min(hi, base - max(0, d - 2) * FILL)
			else
				local base = edge + (if r.drive then -0.45 else 0.3)
				hi = base + max(0, d - 3) * 0.45
				lo = base - max(0, d - 3) * FILL
			end
			h = clamp(h, lo, hi)
			if d < 1.5 then
				cap = min(cap, edge - (if ditch > 0 then 0.8 else 0))
			end
		end
	end
	-- Wide corners reach further from both roads than their edges do
	for _, item in (model.mouths[key] or {}) :: { Mouth } do
		if Junctions.inZone({ item.area }, x, z, 5) then
			cap = min(cap, Junctions.height(item.leg, x, z) - Terrain.GAP)
		end
	end
	-- Keep banks below the line of sight of a driver waiting to join the road beside them
	for _, item in (model.zones[key] or {}) :: { Watch } do
		if Junctions.inZone({ item.zone }, x, z, 0) then
			for _, hit in hits do
				if hit.road == item.major and past(hit) > 0 then
					-- Follow the sight line through here on to the road: where it lands, and how far along it we are
					local f = max(0.05, 1 - hit.d / item.off)
					local target =
						clamp(item.s + (hit.s - item.s) / f, item.s - item.far, item.s + item.far)
					local line = item.y + (Roads.read(hit.road, hit.road.y, target) - item.y) * f
					h = min(h, max(line + 2, Roads.surface(hit.road, hit.s, hit.o) - 1.6))
				end
			end
		end
	end
	return min(h, cap)
end

-- What the ground is made of: a Roblox terrain material name. `slope` is rise over run, if the caller knows it.
function Terrain.material(
	model: Model,
	x: number,
	z: number,
	height: number?,
	slope: number?
): string
	local h = height or Terrain.height(model, x, z)
	local lean = slope
		or sqrt(
			((Terrain.height(model, x + 4, z) - h) / 4) ^ 2
				+ ((Terrain.height(model, x, z + 4) - h) / 4) ^ 2
		)
	local speck = math.noise(x / 23, z / 23, 5)
	local nearest = 1e9
	for _, hit in Roads.near(model.index, x, z) do
		if not onSpan(hit.road, hit.s) then
			nearest = min(
				nearest,
				if hit.d < Roads.read(hit.road, hit.road.med, hit.s) - 2 then 1 else past(hit)
			)
		end
	end
	if nearest < 0.5 then
		return "Ground"
	end
	local river = Land.riverDist(x, z)
	if river < 120 and h < Land.riverLevel(z) + 1.2 then
		return if speck > 0.05 then "Rock" else "Mud"
	end
	local shore = Land.lakeDist(x, z)
	if shore < 80 and h < Land.LAKE + 1.6 then
		return if h < Land.LAKE - 4 then "Mud" else "Sand"
	end
	if lean > 0.8 then
		return "Rock"
	end
	if Land.brook(x, z) < 9 then
		return "Rock"
	end
	for _, site in (model.sites[(x // CELL) * 8192 + z // CELL] or {}) :: { Sites.Site } do
		local u, v = Sites.locate(site, x, z)
		if u > site.u0 - 4 and u < site.u1 + 4 and v > 0 and v < site.v1 + 4 then
			for _, pad in site.pads do
				if u > pad.u0 and u < pad.u1 and v > pad.v0 and v < pad.v1 then
					return "Ground"
				end
			end
			return "LeafyGrass" -- a lawn: the material whose blades are not drawn
		end
	end
	if nearest < 9 + 5 * speck then
		return "LeafyGrass" -- mown by the county as far as the mower reaches
	elseif nearest < 26 then
		return "Grass"
	end
	local use = Land.useAt(x, z)
	if use == "woods" or river < 105 then
		return if speck > 0.1 then "LeafyGrass" else "Ground"
	elseif use == "hay" then
		return if speck > 0.45 then "Grass" else "LeafyGrass"
	elseif use == "corn" then
		return "Mud"
	elseif use == "brush" then
		return if speck > 0 then "LeafyGrass" else "Grass"
	end
	return if speck > 0.5 then "LeafyGrass" else "Grass"
end

return Terrain
