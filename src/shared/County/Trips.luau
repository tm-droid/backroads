--!strict
-- The line a careful driver would take from one place to another: along the right lanes and through each turn.
-- For the map, the route in the job papers, traffic and test drives.
local Lanes = require(script.Parent.Lanes)

local Trips = {}
type Leg = { road: string, way: number, a: number, b: number }
local STEP = 14 -- studs between points

local function parts(node: string): (string?, number, number)
	local road, way, s = string.match(node, "^(.-)|(.-)|(.-)$")
	return road, tonumber(way) or 0, tonumber(s) or 0
end

function Trips.path(net: Lanes.Net, from: string, to: string): { Vector3 }?
	local _, back = Lanes.from(net, from)
	local chain, here = {}, "@" .. to
	while back[here] do
		here = back[here]
		if string.sub(here, 1, 1) ~= "@" then
			table.insert(chain, 1, here)
		end
	end
	if #chain == 0 then
		return nil
	end
	local legs: { Leg } = {}
	for _, node in chain do
		local road, way, s = parts(node)
		local last = legs[#legs]
		if last and last.road == road and last.way == way then
			last.b = s
		else
			table.insert(legs, { road = road :: string, way = way, a = s, b = s })
		end
	end
	local lane: { [string]: Lanes.Lane } = {}
	for _, l in net.lanes do
		if l.index == 1 then
			lane[l.road .. l.way] = l
		end
	end
	local all: { [string]: Lanes.Lane } = {}
	for _, l in net.lanes do
		all[l.id] = l
	end
	local bends: { [number]: Lanes.Turn } = {}
	for i = 1, #legs - 1 do
		local p, q = legs[i], legs[i + 1]
		local best, near = nil :: Lanes.Turn?, 1e9
		for _, t in net.turns do
			local a, b = all[t.from], all[t.to]
			if a.road == p.road and a.way == p.way and b.road == q.road and b.way == q.way then
				local off = math.abs(t.exit - p.b) + math.abs(t.enter - q.a)
				if off < near then
					best, near = t, off
				end
			end
		end
		if best then
			p.b, q.a = best.exit, best.enter
			bends[i] = best
		end
	end
	local line: { Vector3 } = {}
	for i, leg in legs do
		local l = lane[leg.road .. leg.way]
		local long = (leg.b - leg.a) * leg.way
		-- Two junctions close together can leave nothing to drive between them
		if long > 0 then
			local count = math.max(1, math.ceil(long / STEP))
			for k = 0, count do
				local x, y, z = net.point(l, leg.a + (leg.b - leg.a) * k / count)
				table.insert(line, Vector3.new(x, y, z))
			end
		end
		if bends[i] then
			for k = 2, #bends[i].points - 1 do
				local p = bends[i].points[k]
				table.insert(line, Vector3.new(p[1], p[2], p[3]))
			end
		end
	end
	return line
end

return Trips
