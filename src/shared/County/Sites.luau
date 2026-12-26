--!strict
-- Turns places into plots: buildings, yards, driveways, parking and the spot where a vehicle stops.
-- Plot measurements: u runs along the road, v runs away from it, starting at the outer edge of the verge or pavement.
local Junctions = require(script.Parent.Junctions)
local Kinds = require(script.Parent.Kinds)
local Land = require(script.Parent.Land)
local Places = require(script.Parent.Places)
local Rng = require(script.Parent.Rng)
local Roads = require(script.Parent.Roads)

local Sites = {}

export type Spot = { x: number, y: number, z: number, hx: number, hz: number } -- position and the way the vehicle points
export type Building = {
	kind: string,
	x: number,
	y: number,
	z: number,
	fx: number,
	fz: number,
	w: number,
	d: number,
	h: number,
} -- fx, fz: the way the front faces
export type Pad = { u0: number, u1: number, v0: number, v1: number, surface: string }
export type Site = {
	id: string,
	name: string,
	kind: string,
	area: string,
	serves: string,
	spawn: boolean,
	address: string,
	road: Roads.Road,
	s: number,
	side: number,
	x: number,
	z: number,
	ux: number,
	uz: number,
	vx: number,
	vz: number, -- corner of the plot frame and its two directions
	y: number, -- height of the yard
	u0: number,
	u1: number,
	v1: number, -- extent; v starts at 0
	flat: boolean, -- the ground is levelled for it
	buildings: { Building },
	pads: { Pad },
	drives: { { u: number, len: number, half: number, surface: string } },
	stop: Spot,
	spots: { Spot },
	problem: string?,
}

local kinds: { [string]: Kinds.Kind } = {}
for _, k in Kinds do
	kinds[k.id] = k
end
Sites.kinds = kinds

function Sites.at(site: Site, u: number, v: number): (number, number)
	return site.x + site.ux * u + site.vx * v, site.z + site.uz * u + site.vz * v
end

-- Plot position of a map point.
function Sites.locate(site: Site, x: number, z: number): (number, number)
	local dx, dz = x - site.x, z - site.z
	return dx * site.ux + dz * site.uz, dx * site.vx + dz * site.vz
end

type Spec = {
	buildings: { { any } },
	pads: { { any } },
	drives: { { any } },
	stop: { number },
	spots: { { number } },
	u0: number,
	u1: number,
	v1: number,
	flat: boolean?,
	kerb: boolean?,
	bay: boolean?,
}

-- Each plan returns buildings { kind, u, v, turn, across? }, yards { u0, u1, v0, v1, surface }, driveways { u, length, half width, surface },
-- and the stop { u, v, heading u, heading v }. m is 1 or -1 and mirrors the plot.
local plans: { [string]: (k: Kinds.Kind, gap: number, m: number, town: boolean) -> Spec } = {}

function plans.house(k, gap, m, town)
	local u = m * (k.w / 2 + 13)
	local surface = if town then "asphalt" else "gravel"
	return {
		buildings = { { k.id, 0, gap + k.d / 2, 0 } },
		pads = {},
		drives = { { u, gap + k.d * 0.8, 6, surface } },
		stop = { u, gap + 10, 0, 1 },
		spots = { { u, gap + k.d * 0.8 - 11, 0, 1 } },
		u0 = -k.w / 2 - 27,
		u1 = k.w / 2 + 27,
		v1 = gap + k.d + (if town then 18 else 34),
	}
end

function plans.farm(k, gap, m, _town)
	local barn = kinds.barn
	return {
		buildings = {
			{ k.id, -46 * m, gap + k.d / 2, 0 },
			{ "barn", 56 * m, gap + 58 + barn.d / 2, 0 },
			{ "silo", 94 * m, gap + 76, 0 },
			{ "silo", 96 * m, gap + 98, 0 },
			{ "machine_shed", -52 * m, gap + 146, 0 },
		},
		pads = { { -14, 30, gap + 46, gap + 126, "gravel" } },
		drives = { { 6 * m, gap + 50, 8, "gravel" } },
		stop = { 6 * m, gap + 70, 0, 1 },
		spots = { { 18 * m, gap + 104, 0, 1 }, { -4 * m, gap + 104, 0, 1 } },
		u0 = -112,
		u1 = 112,
		v1 = gap + 176,
	}
end

function plans.shop(k, gap, _m, _town)
	local half = math.max(k.w / 2 + 12, 76)
	local spots = {}
	local count = math.floor((half * 2 - 20) / 11)
	for i = 1, math.min(count, 14) do
		table.insert(spots, { (i - (math.min(count, 14) + 1) / 2) * 11, gap + 46, 0, 1 })
	end
	return {
		buildings = { { k.id, 0, gap + 64 + k.d / 2, 0 } },
		pads = { { -half, half, gap, gap + 60, "asphalt" } },
		drives = { { -half + 18, gap + 4, 12, "asphalt" }, { half - 18, gap + 4, 12, "asphalt" } },
		stop = { 0, gap + 16, 1, 0 },
		spots = spots,
		u0 = -half - 6,
		u1 = half + 6,
		v1 = gap + 74 + k.d,
	}
end

function plans.gas(k, gap, _m, _town)
	local spots = {}
	for i = -2, 2 do
		table.insert(spots, { i * 11, gap + 92, 0, 1 })
	end
	return {
		buildings = { { "gas_canopy", 0, gap + 38, 0 }, { k.id, 0, gap + 110 + k.d / 2, 0 } },
		pads = { { -78, 78, gap, gap + 106, "asphalt" } },
		drives = { { -56, gap + 4, 13, "asphalt" }, { 56, gap + 4, 13, "asphalt" } },
		stop = { 0, gap + 29, 1, 0 },
		spots = spots,
		u0 = -84,
		u1 = 84,
		v1 = gap + 118 + k.d,
	}
end

function plans.yard(k, gap, m, _town)
	local w, d, across = k.w, k.d, 0
	if d > w * 1.5 then
		w, d, across = d, w, 1 -- long side to the road
	end
	local half = w / 2 + 16
	local gravel = k.id ~= "school" and k.id ~= "mill" and k.id ~= "depot"
	local spots = {}
	local count = math.min(6, (half * 2 - 8) // 14)
	for i = 1, count do
		table.insert(spots, { (i - (count + 1) / 2) * 14, gap + 48, 0, 1 })
	end
	local buildings: { { any } } = { { k.id, 0, gap + 66 + d / 2, across } }
	local u0, u1 = -half - 6, half + 6
	if k.id == "county_garage" then
		table.insert(buildings, { "salt_shed", half + 46, gap + 64, 0 } :: { any })
		u1 += 84
	end
	return {
		buildings = buildings,
		pads = { { -half, half, gap, gap + 62, if gravel then "gravel" else "asphalt" } },
		drives = { { -m * (half - 24), gap + 4, 14, if gravel then "gravel" else "asphalt" } },
		stop = { 0, gap + 18, 1, 0 },
		spots = spots,
		u0 = u0,
		u1 = u1,
		v1 = gap + 76 + d,
	}
end

function plans.hall(k, gap, m, _town)
	if k.id == "fire_hall" then
		return {
			buildings = { { k.id, 0, gap + k.d / 2, 0 } },
			pads = { { -k.w / 2, k.w / 2, 8, gap - 1, "asphalt" } },
			drives = { { 0, 12, 30, "asphalt" } },
			stop = { 0, gap - 14, 0, 1 },
			spots = { { -24, gap - 12, 0, -1 }, { 24, gap - 12, 0, -1 } },
			u0 = -k.w / 2 - 8,
			u1 = k.w / 2 + 8,
			v1 = gap + k.d + 14,
		}
	end
	local a, b = m * (k.w / 2 + 10), m * (k.w / 2 + 62)
	local mid = (a + b) / 2
	return {
		buildings = { { k.id, 0, gap + k.d / 2, 0 } },
		pads = { { math.min(a, b), math.max(a, b), gap, gap + 56, "gravel" } },
		drives = { { mid, gap + 4, 10, "gravel" } },
		stop = { mid, gap + 16, 0, 1 },
		spots = {
			{ mid - 16, gap + 42, 0, 1 },
			{ mid, gap + 42, 0, 1 },
			{ mid + 16, gap + 42, 0, 1 },
		},
		u0 = math.min(-k.w / 2, a, b) - 8,
		u1 = math.max(k.w / 2, a, b) + 8,
		v1 = gap + math.max(k.d, 56) + 14,
	}
end

function plans.street(k, gap, _m, _town)
	return {
		buildings = { { k.id, 0, gap + k.d / 2 + 0.5, 0 } },
		pads = {},
		drives = {},
		stop = { 0, 0, 0, 0 },
		spots = {},
		u0 = -k.w / 2 - (if gap > 0 then 5 else 0),
		u1 = k.w / 2 + (if gap > 0 then 5 else 0),
		v1 = gap + k.d + 4,
		kerb = true,
	}
end

function plans.green(_k, _gap, _m, _town)
	return {
		buildings = { { "bandstand", 0, 46, 0 } },
		pads = {},
		drives = {},
		stop = { 0, 0, 0, 0 },
		spots = {},
		u0 = -44,
		u1 = 44,
		v1 = 92,
		kerb = true,
	}
end

function plans.bay(k, _gap, _m, _town)
	return {
		buildings = { { k.id, 0, 6 + k.d / 2, 0 } },
		pads = {},
		drives = {},
		stop = { 0, 0, 0, 0 },
		spots = {},
		u0 = -k.w / 2 - 6,
		u1 = k.w / 2 + 6,
		v1 = k.d + 14,
		bay = true,
	}
end

function plans.none(_k, _gap, _m, _town)
	return {
		buildings = {},
		pads = {},
		drives = {},
		stop = { 0, 0, 0, 0 },
		spots = {},
		u0 = -20,
		u1 = 20,
		v1 = 8,
		flat = false,
		bay = true,
	}
end

local BAY = 17 -- how far a pull-off widens the road

-- Pull-offs are part of the road: a stretch of wide gravel edge.
function Sites.widen(byId: { [string]: Roads.Road })
	for _, p in Places.list do
		if p.length then
			local r = byId[p.road]
			local s, o = Roads.project(r, p.near[1], p.near[2])
			local rim = if o >= 0 then r.rr else r.rl
			for i = 1, r.n do
				local far = math.abs((i - 1) * r.ds - s) - p.length / 2
				if far < 45 then
					rim[i] += BAY * (1 - Land.smooth(0, 45, far))
				end
			end
		end
	end
end

local function rimAt(r: Roads.Road, s: number, side: number): number
	return Roads.read(r, if side > 0 then r.rr else r.rl, s)
end

local function make(p: any, r: Roads.Road, s: number, side: number, m: number): Site
	local k: Kinds.Kind = kinds[p.kind]
		or {
			id = "none",
			w = 0,
			d = 0,
			h = 0,
			plan = "none",
			roof = "flat",
			colour = { 0, 0, 0 },
			note = "",
		}
	local class = Roads.part(r, s).class
	local town = class == "street" or class == "main" or p.area == "Pell Falls"
	local plan = p.plan or k.plan
	if town and (k.id == "town_hall" or k.id == "library") then
		plan = "street"
	end
	local gap = p.gap
		or (if plan == "street" then 0 elseif plan == "shop" or plan == "gas" then 10 else 24)
	local spec = plans[plan](k, gap, m, town)
	local x0, z0, hx, hz = Roads.at(r, s)
	local vx, vz = -hz * side, hx * side
	local rim = rimAt(r, s, side)
	local site: Site = {
		id = p.id,
		name = p.name,
		kind = p.kind,
		area = p.area or Places.areaAt(p.near[1], p.near[2]),
		serves = p.serves or "home",
		spawn = p.spawn == true,
		address = "",
		road = r,
		s = s,
		side = side,
		x = x0 + vx * rim,
		z = z0 + vz * rim,
		ux = hx,
		uz = hz,
		vx = vx,
		vz = vz,
		y = 0,
		u0 = spec.u0,
		u1 = spec.u1,
		v1 = spec.v1,
		flat = spec.flat ~= false,
		buildings = {},
		pads = {},
		drives = {},
		stop = { x = 0, y = 0, z = 0, hx = 0, hz = 0 },
		spots = {},
	}
	-- Height of the yard: near the natural ground, but never a cliff above or below the road
	local edge = Roads.surface(r, s, side * rim)
		+ (if Roads.class(r, s).walk > 0 then 0.5 else -0.3)
	local sum, count = 0, 0
	for _, a in { 0.15, 0.5, 0.85 } do
		for _, b in { 0.2, 0.55, 0.9 } do
			local x, z = Sites.at(site, spec.u0 + (spec.u1 - spec.u0) * a, spec.v1 * b)
			sum += Land.natural(x, z)
			count += 1
		end
	end
	local reach = if spec.kerb or spec.bay then 0 else gap
	local lo, hi = edge - 0.3 - reach * 0.07, edge + 0.3 + reach * 0.09
	-- and no driveway steeper than a car likes
	for i, q in spec.drives do
		local x, z = Sites.at(site, q[1], 0)
		local at = Roads.project(r, x, z)
		local pave = Roads.read(r, if side > 0 then r.pr else r.pl, at)
		local start, run = Roads.surface(r, at, side * (pave + 4)), (rim - pave - 8 + q[2]) * 0.13
		local a, b = math.max(lo, start - run), math.min(hi, start + run)
		if i > 1 and a > b or run <= 0 then
			site.problem = "driveway too steep"
		end
		if a > b then
			a, b = start - run, start + run
		end
		lo, hi = a, b
	end
	site.y = math.clamp(sum / count, lo, hi)
	for _, b in spec.buildings do
		local kind = kinds[b[1]]
		local x, z = Sites.at(site, b[2], b[3])
		local fx, fz = -vx, -vz
		if b[4] == 1 then
			fx, fz = hx * m, hz * m
		end
		table.insert(site.buildings, {
			kind = b[1],
			x = x,
			y = site.y,
			z = z,
			fx = fx,
			fz = fz,
			w = kind.w,
			d = kind.d,
			h = kind.h,
		})
	end
	for _, q in spec.pads do
		table.insert(site.pads, { u0 = q[1], u1 = q[2], v0 = q[3], v1 = q[4], surface = q[5] })
	end
	for _, q in spec.drives do
		table.insert(site.drives, { u = q[1], len = q[2], half = q[3], surface = q[4] })
	end
	local function spot(q: { number }): Spot
		local x, z = Sites.at(site, q[1], q[2])
		return { x = x, y = site.y, z = z, hx = hx * q[3] + vx * q[4], hz = hz * q[3] + vz * q[4] }
	end
	if spec.kerb or spec.bay then
		-- Stop on the road's own edge, pointing the way traffic goes on this side
		local o = if spec.bay
			then Roads.read(r, if side > 0 then r.pr else r.pl, s) + 9
			else r.line[1] + 0
		if spec.kerb then
			o = Roads.read(r, r.line, s) + 4.5
		end
		local function park(at: number): Spot
			local x, z = Roads.point(r, at, side * o)
			local _, _, ax, az = Roads.at(r, at)
			return {
				x = x,
				y = Roads.surface(r, at, side * o),
				z = z,
				hx = ax * side,
				hz = az * side,
			}
		end
		site.stop = park(s)
		if spec.bay or p.spawn then
			for i = -1, 1 do
				table.insert(site.spots, park(s + i * 24))
			end
		end
	else
		site.stop = spot(spec.stop)
		for _, q in spec.spots do
			table.insert(site.spots, spot(q))
		end
	end
	return site
end

-- Why a plot cannot go here, or nil.
local function trouble(
	site: Site,
	others: { Site },
	index: Roads.Index,
	zones: { Junctions.Zone },
	picky: boolean
): string?
	if site.problem == "driveway too steep" then
		return site.problem
	end
	local wide, deep = site.u1 - site.u0, site.v1
	for a = 0, math.ceil(wide / 11) do
		for b = 0, math.ceil(deep / 11) do
			local u, v =
				site.u0 + wide * a / math.ceil(wide / 11), 3 + (deep - 3) * b / math.ceil(deep / 11)
			local x, z = Sites.at(site, u, v)
			for _, hit in Roads.near(index, x, z) do
				if
					hit.d
					< rimAt(hit.road, hit.s, if hit.o >= 0 then 1 else -1)
						+ (if hit.road == site.road and v < 12 then 0 else 6)
				then
					return "on road " .. hit.road.id
				end
			end
			if Land.riverDist(x, z) < 74 or Land.lakeDist(x, z) < 10 or Land.brook(x, z) < 26 then
				return "in water"
			end
		end
	end
	if picky then
		local x, z = Sites.at(site, (site.u0 + site.u1) / 2, deep * 0.6)
		if
			math.max(math.abs(x), math.abs(z)) > 3620
			or math.abs(Land.natural(x, z) - site.y) > 12
		then
			return "too steep"
		end
	end
	for _, b in site.buildings do
		for _, q in { { 0, 0 }, { -1, -1 }, { -1, 1 }, { 1, -1 }, { 1, 1 } } do
			local x = b.x + b.fx * q[1] * b.d / 2 - b.fz * q[2] * b.w / 2
			local z = b.z + b.fz * q[1] * b.d / 2 + b.fx * q[2] * b.w / 2
			if Junctions.inZone(zones, x, z, 1) then
				return "blocks the view at a junction"
			end
		end
	end
	for _, o in others do
		if math.abs(o.x - site.x) + math.abs(o.z - site.z) < 700 then
			local clear = false
			for _, pair in { { site, o }, { o, site } } do
				-- Apart along either axis of the first plot?
				local lo1, hi1, lo2, hi2 = 1e9, -1e9, 1e9, -1e9
				for _, c in
					{
						{ pair[2].u0, 0 },
						{ pair[2].u1, 0 },
						{ pair[2].u0, pair[2].v1 },
						{ pair[2].u1, pair[2].v1 },
					}
				do
					local x, z = Sites.at(pair[2], c[1], c[2])
					local u, v = Sites.locate(pair[1], x, z)
					lo1, hi1, lo2, hi2 =
						math.min(lo1, u), math.max(hi1, u), math.min(lo2, v), math.max(hi2, v)
				end
				clear = clear
					or lo1 > pair[1].u1 - 0.6
					or hi1 < pair[1].u0 + 0.6
					or lo2 > pair[1].v1
					or hi2 < 0
			end
			if not clear then
				return "overlaps " .. o.id
			end
		end
	end
	return nil
end
Sites.trouble = trouble

function Sites.build(
	byId: { [string]: Roads.Road },
	index: Roads.Index,
	zones: { Junctions.Zone }
): { Site }
	local sites: { Site } = {}
	for _, p in Places.list do
		local r = byId[p.road]
		local s, o = Roads.project(r, p.near[1], p.near[2])
		local side = if o >= 0 then 1 else -1
		local site = make(p, r, s, side, 1)
		site.problem = trouble(site, sites, index, zones, false)
		if site.problem then
			local other = make(p, r, s, side, -1)
			local still = trouble(other, sites, index, zones, false)
			if not still then
				site = other
			end
		end
		table.insert(sites, site)
	end
	for n, row in Places.rows do
		local r = byId[row.road]
		local a, b =
			Roads.project(r, row.from[1], row.from[2]), Roads.project(r, row.to[1], row.to[2])
		local count = math.max(1, math.floor(math.abs(b - a) / row.every))
		for i = 0, count do
			local lean = Rng.hash(n, i, 41) - 0.5
			local wobble = if row.every > 150 then 0.6 else 0.1
			local s0 = a + math.sign(b - a) * (i + lean * wobble) * row.every
			local kind = row.kinds[1 + math.floor(Rng.hash(n, i, 42) * #row.kinds)]
			local gap = row.gap * (0.8 + 0.5 * Rng.hash(n, i, 43))
			local m = if Rng.hash(n, i, 44) < 0.5 then 1 else -1
			local id = ("home_%s_%d_%d"):format(row.road, n, i)
			-- Try a little either way before giving up on this one
			for _, shift in { 0, 24, -24, 48, -48 } do
				local s = s0 + shift
				if s > 60 and s < r.len - 30 then
					local site = make(
						{ id = id, name = "", kind = kind, area = row.area, gap = gap },
						r,
						s,
						row.side,
						m
					)
					if not trouble(site, sites, index, zones, true) then
						table.insert(sites, site)
						break
					end
				end
			end
		end
	end
	-- Street numbers: up along the road, odd on one side and even on the other
	local used: { [string]: boolean } = {}
	for _, site in sites do
		local part = Roads.part(site.road, site.s)
		local number = 10
			+ math.floor((site.s - part.s) / 16) * 2
			+ (if site.side > 0 then 1 else 0)
		while used[number .. part.name] do
			number += 2
		end
		used[number .. part.name] = true
		site.address = number .. " " .. part.name
		if site.name == "" then
			site.name = site.address
		end
	end
	return sites
end

-- Driveways as short straight roads from the road to the yard.
function Sites.driveways(sites: { Site }): { Roads.Road }
	local out = {}
	for _, site in sites do
		for i, q in site.drives do
			local ex, ez = Sites.at(site, q.u, q.len)
			local x, z = Sites.at(site, q.u, 0)
			table.insert(
				out,
				Roads.drive(
					("drive_%s_%d"):format(site.id, i),
					site.id,
					site.road,
					x,
					z,
					ex,
					ez,
					q.half,
					q.surface,
					site.y
				)
			)
		end
	end
	return out
end

return Sites
