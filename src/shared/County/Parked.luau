--!strict
--[[
Where cars stand parked: along Main Street, in shop yards, on driveways and in farmyards. Always the same ones, so that
the town is recognisable. Never in a lane, a junction, a building or the places where a player's vehicle has to stop.
]]
local Rng = require(script.Parent.Rng)
local Roads = require(script.Parent.Roads)
local Sites = require(script.Parent.Sites)

export type Parked = {
	x: number,
	y: number,
	z: number,
	hx: number,
	hz: number, -- the way the car points
	kind: number, -- 0 to 1, for choosing the vehicle
	paint: number, -- 1 to 12
	big: boolean, -- likely a work vehicle
}

local Parked = {}
Parked.LONG, Parked.WIDE = 19.7, 7.2 -- studs, the longest and widest that may be put there
local PITCH = 25 -- from one parked car to the next along a kerb
local CLEAR = 25 -- from a place where a player's vehicle stops

-- How full each kind of yard is
local FULL = { shop = 0.42, gas = 0.3, yard = 0.45, hall = 0.4 }
local HOME = {
	village_house = 0.72,
	cape_house = 0.75,
	ranch_house = 0.8,
	farmhouse = 0.85,
	trailer_home = 0.85,
	camp = 0.4,
}

function Parked.list(data: any): { Parked }
	local out: { Parked } = {}
	local stops: { { number } } = {}
	for _, site in data.sites do
		table.insert(stops, { site.stop.x, site.stop.z })
		if site.spawn then
			for _, p in site.spots do
				table.insert(stops, { p.x, p.z })
			end
		end
	end
	local function free(x: number, z: number): boolean
		for _, p in stops do
			if (p[1] - x) ^ 2 + (p[2] - z) ^ 2 < CLEAR ^ 2 then
				return false
			end
		end
		return true
	end
	local function add(
		x: number,
		y: number,
		z: number,
		hx: number,
		hz: number,
		share: number,
		big: boolean
	)
		local a, b = math.floor(x), math.floor(z)
		if Rng.hash(a, b, 71) > share or not free(x, z) then
			return
		end
		-- Nobody parks perfectly
		local skew = (Rng.hash(a, b, 72) - 0.5) * 0.05
		local c, s = math.cos(skew), math.sin(skew)
		table.insert(out, {
			x = x,
			y = y,
			z = z,
			hx = hx * c - hz * s,
			hz = hx * s + hz * c,
			kind = Rng.even(a, b, 73),
			paint = 1 + math.floor(Rng.even(a, b, 74) * 12),
			big = big,
		})
	end

	-- Kerbs
	for _, r in data.roads do
		local shut: { { number } } = {} -- stretches with junctions, crossings and driveways
		for _, list in { data.legs, data.mouths } do
			for _, leg in list do
				if leg.major == r then
					table.insert(shut, { leg.lo - 34, leg.hi + 34 })
				end
			end
		end
		for s = PITCH, r.len - PITCH, PITCH do
			if Roads.part(r, s).class == "main" and Roads.part(r, s + PITCH).class == "main" then
				local open = s > 60 and s < r.len - 60
				for _, gap in shut do
					if s > gap[1] and s < gap[2] then
						open = false
						break
					end
				end
				if open then
					for side = -1, 1, 2 do
						local o = side * (Roads.read(r, r.line, s) + 4.7)
						local x, z = Roads.point(r, s, o)
						local _, _, ax, az = Roads.at(r, s)
						add(x, Roads.surface(r, s, o), z, ax * side, az * side, 0.46, false)
					end
				end
			end
		end
	end

	-- Yards and driveways
	for _, site in data.sites do
		local kind = Sites.kinds[site.kind]
		local home = HOME[site.kind]
		local drive = site.drives[1]
		if home and drive and kind then
			if site.kind == "farmhouse" and #site.buildings > 1 then
				for _, p in site.spots do
					add(p.x, site.y, p.z, p.hx, p.hz, 0.6, true)
				end
			else
				-- At the head of the driveway, clear of the spot where deliveries stop
				local _, stop = Sites.locate(site, site.stop.x, site.stop.z)
				local v = math.max(stop + CLEAR + 1, drive.len - Parked.LONG / 2)
				if v + Parked.LONG / 2 < site.v1 then
					local x, z = Sites.at(site, drive.u, v)
					local out_ = if Rng.hash(math.floor(x), math.floor(z), 75) < 0.25 then -1 else 1
					add(x, site.y, z, site.vx * out_, site.vz * out_, home, false)
				end
			end
		elseif kind and FULL[kind.plan] and not site.spawn then
			for _, p in site.spots do
				add(
					p.x,
					p.y,
					p.z,
					p.hx,
					p.hz,
					FULL[kind.plan],
					kind.plan == "yard" and site.kind ~= "school"
				)
			end
		end
	end
	return out
end

return Parked
