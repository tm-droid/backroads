--!strict
--[[
Traffic as plain rules: cars that wander the lanes, keep their distance, slow for bends, stop at stop signs and
lights, and wait for a gap. Nothing here touches the game world, so it can be tested outside Studio.
Studs, seconds and studs a second throughout.
]]
local Pilot = require(script.Parent.Parent.Drive.Pilot)
local Classes = require(script.Parent.Classes)
local Lanes = require(script.Parent.Lanes)
local Rng = require(script.Parent.Rng)
local Roads = require(script.Parent.Roads)
local Signals = require(script.Parent.Signals)
local Sites = require(script.Parent.Sites)

local Flow = {}
local STEP = 14
local PULL, BRAKE = 1.7 / 0.28, 2.4 / 0.28
local HARD = 7.5 / 0.28
local GAP = 7 -- left between bumpers when standing
-- A school bus at a house: how long it stands with its red lamps going, and how far off everyone else must stop
local ABOARD, CLEAR_OF_BUS = 11, 6 / 0.28

type Mark = {
	i: number, -- the point on the line to stop at
	signal: boolean?,
	major: boolean?,
	stop: boolean?,
	yield: boolean?,
	house: boolean?, -- children get on here
	middle: Vector3,
	held: number, -- seconds stood there
	passed: boolean?,
}
export type Car = {
	id: number,
	kind: string,
	long: number,
	base: number, -- between the axles
	paint: number,
	temper: number,
	lane: string,
	s: number,
	line: { Vector3 },
	limits: { number },
	caps: { number },
	at: { number }, -- distance along the line of each point
	marks: { Mark },
	blinks: { { from: number, to: number, side: number } },
	d: number,
	v: number,
	i: number,
	stuck: number,
	brake: boolean,
	blink: number, -- -1 left, 1 right
	horn: boolean,
	school: number?, -- a school bus: 0 driving, 1 about to stop, 2 standing with the red lamps going
	position: Vector3,
	facing: Vector3,
}
-- Anything a driver must not hit
export type Thing = {
	position: Vector3,
	facing: Vector3,
	v: number,
	long: number,
	car: Car?,
	person: boolean?,
	crossing: boolean?, -- not there yet
}
export type Flow = {
	net: Lanes.Net,
	data: any,
	cars: { Car },
	dice: Rng.Rng,
	turns: { [string]: { Lanes.Turn } },
	lanes: { [string]: Lanes.Lane },
	crossings: { [string]: { { s: number, reach: number } } },
	mouths: { [string]: { number } }, -- along each road, where another one meets it
	houses: { [string]: { number } }, -- along each road, where a school bus may stop
	starts: { { lane: Lanes.Lane, s: number, at: Vector3 } },
	nextId: number,
}

local function onward(flow: Flow, lane: string, s: number): boolean
	local way = flow.lanes[lane].way
	for _, t in flow.turns[lane] or {} do
		if (t.exit - s) * way > 30 then
			return true
		end
	end
	return false
end

function Flow.new(net: Lanes.Net, data: any, seed: number): Flow
	local flow: Flow = {
		net = net,
		data = data,
		cars = {},
		dice = Rng.new(seed),
		turns = {},
		lanes = {},
		crossings = {},
		mouths = {},
		houses = {},
		starts = {},
		nextId = 1,
	}
	for _, l in net.lanes do
		flow.lanes[l.id] = l
	end
	for _, t in net.turns do
		flow.turns[t.from] = flow.turns[t.from] or {}
		table.insert(flow.turns[t.from], t)
	end
	for id, list in flow.turns do
		local way = flow.lanes[id].way
		table.sort(list, function(a, b)
			return a.exit * way < b.exit * way
		end)
	end
	for _, leg in data.legs do
		local id = leg.major.id
		flow.mouths[id] = flow.mouths[id] or {}
		table.insert(flow.mouths[id], leg.tie.s)
		if leg.road.control == "signal" then
			flow.crossings[id] = flow.crossings[id] or {}
			table.insert(flow.crossings[id], { s = leg.tie.s, reach = leg.radius + 26 })
		end
	end
	for _, site in data.sites do
		local drive = site.drives[1]
		if
			drive and string.match(site.id, "^home_")
			or drive and string.match(site.id, "^farm_")
		then
			local x, z = Sites.at(site, drive.u, 0)
			local s = Roads.project(site.road, x, z)
			local id = site.road.id
			flow.houses[id] = flow.houses[id] or {}
			table.insert(flow.houses[id], s)
		end
	end
	for _, list in flow.houses do
		table.sort(list)
	end
	for _, l in net.lanes do
		for s = math.min(l.from, l.to) + 60, math.max(l.from, l.to) - 60, 70 do
			if onward(flow, l.id, s + l.way * 60) then
				local x, y, z = net.point(l, s)
				table.insert(flow.starts, { lane = l, s = s, at = Vector3.new(x, y, z) })
			end
		end
	end
	return flow
end

local function add(car: Car, p: Vector3, limit: number)
	local n = #car.line
	local far = if n > 0 then (p - car.line[n]).Magnitude else 0
	if n > 0 and far < 0.5 then
		return
	end
	table.insert(car.line, p)
	table.insert(car.limits, limit * car.temper)
	table.insert(car.at, (car.at[n] or 0) + far)
end

-- Choose the next turning and add the way there
local function extend(flow: Flow, car: Car): boolean
	-- Drop what is well behind
	local drop = 0
	while car.at[drop + 2] and car.at[drop + 2] < car.d - 60 do
		drop += 1
	end
	if drop > 0 then
		for _, list in { car.line, car.limits, car.at } :: { any } do
			table.move(list, drop + 1, #list + drop, 1)
		end
		for k = #car.marks, 1, -1 do
			car.marks[k].i -= drop
			if car.marks[k].passed then
				table.remove(car.marks, k)
			end
		end
		car.i = math.max(1, car.i - drop)
	end
	local lane = flow.lanes[car.lane]
	local road, way = flow.data.byId[lane.road], lane.way
	local open = {}
	for _, t in flow.turns[lane.id] or {} do
		if (t.exit - car.s) * way > 30 and onward(flow, t.to, t.enter) then
			table.insert(open, t)
		end
	end
	if #open == 0 then
		return false
	end
	local pick = open[#open]
	for k, t in open do
		if k < #open and Rng.next(flow.dice) < 0.22 then
			pick = t
			break
		end
	end
	-- Where the road ends there may be more than one way to go
	local same = {}
	for _, t in open do
		if math.abs(t.exit - pick.exit) < 2 then
			table.insert(same, t)
		end
	end
	pick = Rng.pick(flow.dice, same)
	local function limit(s: number): number
		return Roads.part(road, s).limit * Classes.MPH
	end
	local first = #car.line
	local long = (pick.exit - car.s) * way
	local count = math.max(1, math.ceil(long / STEP))
	local stations = {}
	for k = 0, count do
		local s = car.s + (pick.exit - car.s) * k / count
		local x, y, z = flow.net.point(lane, s)
		add(car, Vector3.new(x, y, z), limit(s))
		stations[#car.line] = s
	end
	local lit = false
	for _, c in flow.crossings[lane.road] or {} do
		local halt = c.s - way * c.reach
		-- A turn off here is made from the same stopping place
		if (halt - car.s) * way > 10 and (pick.exit - halt) * way > -40 then
			local best = first + 1
			for i, s in stations do
				if (halt - s) * way >= 0 and i > best then
					best = i
				end
			end
			local x, y, z = flow.net.point(lane, c.s)
			local here = (pick.exit - halt) * way < 40
			lit = lit or here
			table.insert(car.marks, {
				i = best,
				signal = true,
				major = true,
				yield = here and pick.control == "yield",
				middle = Vector3.new(x, y, z),
				held = 0,
			})
		end
	end
	if car.school then
		local last = -1e9
		for _, house in flow.houses[lane.road] or {} do
			-- Not all have children, two next door share a stop, and never close to a junction
			local fits = (house - car.s) * way > 150 and (pick.exit - house) * way > 200
			for _, c in flow.crossings[lane.road] or {} do
				fits = fits and math.abs(c.s - house) > c.reach + 120
			end
			-- Nor with its tail across a side road
			for _, mouth in flow.mouths[lane.road] or {} do
				fits = fits and math.abs(mouth - house) > 90
			end
			if fits and math.abs(house - last) > 420 and Rng.next(flow.dice) < 0.6 then
				last = house
				local best = first + 1
				for i, s in stations do
					if (house - s) * way >= 0 and i > best then
						best = i
					end
				end
				table.insert(
					car.marks,
					{ i = best, house = true, middle = car.line[best], held = 0 }
				)
			end
		end
		table.sort(car.marks, function(a, b)
			return a.i < b.i
		end)
	end
	local begin = car.at[#car.line]
	if pick.control ~= "free" and not lit then
		local mid = pick.points[5]
		table.insert(car.marks, {
			i = #car.line,
			signal = pick.control == "signal",
			major = false,
			stop = pick.control == "stop",
			yield = pick.control == "yield",
			middle = Vector3.new(mid[1], mid[2], mid[3]),
			held = 0,
		})
	end
	local slow = if pick.kind == "merge" or pick.kind == "exit"
		then limit(pick.exit)
		else 24 * Classes.MPH
	for k = 2, #pick.points do
		local p = pick.points[k]
		add(car, Vector3.new(p[1], p[2], p[3]), slow)
	end
	local side = if pick.kind == "right" or pick.kind == "exit" then 1 else -1
	table.insert(car.blinks, { from = begin - 130, to = car.at[#car.line], side = side })
	if #car.blinks > 3 then
		table.remove(car.blinks, 1)
	end
	car.lane, car.s = pick.to, pick.enter
	car.caps = Pilot.caps(car.line, car.limits)
	return true
end

local function spot(car: Car, d: number): Vector3
	local i = car.i
	while i > 1 and car.at[i] > d do
		i -= 1
	end
	while i < #car.at - 1 and car.at[i + 1] < d do
		i += 1
	end
	local a, b = car.at[i], car.at[i + 1]
	return car.line[i]:Lerp(car.line[i + 1], math.clamp((d - a) / math.max(b - a, 0.01), 0, 1))
end

local function pose(car: Car)
	while car.i < #car.at - 1 and car.at[car.i + 1] < car.d do
		car.i += 1
	end
	local back, front = spot(car, car.d - car.base / 2), spot(car, car.d + car.base / 2)
	car.position = (back + front) / 2
	local way = front - back
	if way.Magnitude > 0.1 then
		car.facing = way.Unit
	end
	car.blink = 0
	for _, b in car.blinks do
		if car.d > b.from and car.d < b.to then
			car.blink = b.side
		end
	end
end

type Make = { kind: string, long: number, base: number, paint: number, school: boolean? }
function Flow.add(flow: Flow, lane: Lanes.Lane, s: number, make: Make): Car?
	local car: Car = {
		id = flow.nextId,
		kind = make.kind,
		long = make.long,
		base = make.base,
		paint = make.paint,
		temper = Rng.next(flow.dice, 0.9, 1.07),
		lane = lane.id,
		s = s - lane.way * 20,
		line = {},
		limits = {},
		caps = {},
		at = {},
		marks = {},
		blinks = {},
		d = 20,
		v = 0,
		i = 1,
		stuck = 0,
		brake = false,
		blink = 0,
		horn = false,
		school = if make.school then 0 else nil,
		position = Vector3.zero,
		facing = Vector3.xAxis,
	}
	if not extend(flow, car) then
		return nil
	end
	flow.nextId = flow.nextId % 250 + 1
	pose(car)
	car.v = car.caps[car.i] * 0.9
	table.insert(flow.cars, car)
	return car
end

-- Is anyone about to cross the middle of this junction?
local function clear(car: Car, mark: Mark, things: { Thing }, seconds: number): boolean
	for _, t in things do
		if t.car == car or t.person or t.crossing or t.v < 2 then
			continue
		end
		local way = Vector3.new(t.facing.X, 0, t.facing.Z).Unit
		local to = (mark.middle - t.position) * Vector3.new(1, 0, 1)
		local along = to:Dot(way)
		if math.abs(mark.middle.Y - t.position.Y) > 14 or along < -14 or along / t.v > seconds then
			continue
		end
		if (to - way * along).Magnitude > 45 then
			continue
		end
		local same = way:Dot(car.facing)
		if same > 0.75 and (t.position - car.position):Dot(car.facing) < 0 then
			continue -- coming up behind us
		end
		if mark.signal and same > -0.7 then
			continue -- the lights hold the cross traffic
		end
		return false
	end
	return true
end

local FLAT = Vector3.new(1, 0, 1)
-- Room to the next thing on our line, and how fast it is going our way
local function ahead(car: Car, things: { Thing }, reach: number): (number, number, Thing?)
	local best, speed, what = 1e9, 0, nil :: Thing?
	for _, t in things do
		if t.car == car or (t.position - car.position).Magnitude > reach + 30 then
			continue
		end
		if t.crossing and math.abs(t.facing:Dot(car.facing)) > 0.8 then
			continue
		end
		local wide = if t.person then 4.4 else 6
		for i = car.i, #car.line - 1 do
			if car.at[i] - car.d > math.min(reach, best) then
				break
			end
			local a, b = car.line[i] * FLAT, car.line[i + 1] * FLAT
			local ab = b - a
			local k = math.clamp((t.position * FLAT - a):Dot(ab) / math.max(ab:Dot(ab), 0.01), 0, 1)
			local d = car.at[i] + (car.at[i + 1] - car.at[i]) * k - car.d
			if
				d > 0
				and (a + ab * k - t.position * FLAT).Magnitude < wide
				and math.abs(car.line[i].Y - t.position.Y) < 10
			then
				-- A car standing across our way is as deep as it is wide
				local along = math.abs(t.facing:Dot(ab.Unit))
				local room = d
					- car.long / 2
					- (if t.person then 1.5 else t.long / 2 * along + 3.2 * (1 - along))
				if room < best then
					best, speed, what = room, t.v * t.facing:Dot(ab.Unit), t
				end
				break
			end
		end
	end
	return best, speed, what
end

function Flow.step(flow: Flow, dt: number, now: number, others: { Thing })
	local things = table.clone(others)
	for _, c in flow.cars do
		table.insert(things, {
			position = c.position,
			facing = c.facing,
			v = c.v,
			long = c.long,
			car = c,
		})
	end
	-- Where crossing traffic will be in a moment, so that drivers brake for it in time
	local soon: { Thing } = {}
	for _, t in things do
		if t.v > 4 and not t.person then
			for _, ahead in { 0.6, 1.2 } do
				table.insert(soon, {
					position = t.position + t.facing * t.v * ahead,
					facing = t.facing,
					v = 0,
					long = 6,
					car = t.car,
					crossing = true,
				})
			end
		end
	end
	for _, t in soon do
		table.insert(things, t)
	end
	local buses: { Car } = {}
	for _, c in flow.cars do
		if c.school == 2 then
			table.insert(buses, c)
		end
	end
	for k = #flow.cars, 1, -1 do
		local car = flow.cars[k]
		if car.at[#car.at] - car.d < 420 and not extend(flow, car) then
			table.remove(flow.cars, k)
			continue
		end
		local v = car.v
		local a, b = car.at[car.i], car.at[car.i + 1]
		local t = math.clamp((car.d - a) / math.max(b - a, 0.01), 0, 1)
		local want = car.caps[car.i] + (car.caps[car.i + 1] - car.caps[car.i]) * t
		local pull = PULL * (1 - (v / math.max(want, 1)) ^ 4)
		if v > want then
			pull = math.max(-BRAKE * 1.3, (want - v) / 0.4)
		end
		local room, speed, what = ahead(car, things, 60 + v * v / (2 * BRAKE) + v)
		-- Two cars each waiting for the other: the lower number goes
		local other = what and what.car
		if
			other
			and car.stuck > 6
			and other.v < 1
			and car.id < other.id
			and other.facing:Dot(car.facing) < 0.6
		then
			room = 1e9
		end
		if room < 1e8 then
			local wish = GAP
				+ math.max(0, v * 1.3 + v * (v - speed) / (2 * math.sqrt(PULL * BRAKE)))
			pull = math.min(
				pull,
				PULL * (1 - (v / math.max(want, 1)) ^ 4 - (wish / math.max(room, 0.5)) ^ 2)
			)
		end
		-- Everyone stops for a school bus with its red lamps on, from in front as well as from behind, and so does
		-- whoever is about to turn out beside it: what counts is where the way ahead comes near the bus
		for _, bus in buses do
			if bus == car or (bus.position - car.position).Magnitude > 420 then
				continue
			end
			local near = bus.long / 2 + car.long / 2 + CLEAR_OF_BUS
			for i = car.i, #car.line - 1 do
				local left = car.at[i] - car.d
				if left > 420 then
					break
				end
				local to = car.line[i] - bus.position
				local along = to:Dot(bus.facing)
				if math.abs(along) > near or (to - bus.facing * along).Magnitude > 16 then
					continue
				elseif math.abs((car.line[i + 1] - car.line[i]).Unit:Dot(bus.facing)) < 0.7 then
					continue
				end
				-- Whoever is too close to stop when the lamps come on drives past
				if left > -4 and v * v / (2 * math.max(left, 0.5)) < HARD or v < 1 then
					local slow = if left > 0.5 then -v * v / (2 * left) else -v / 0.4
					if -slow > BRAKE * 0.45 or left < 6 then
						pull = math.min(pull, slow)
					end
					if left < 1 then
						pull = math.min(pull, 0)
					end
				end
				break
			end
		end
		if car.school then
			car.school = 0
		end
		for _, m in car.marks do
			if m.passed then
				continue
			end
			local left = car.at[m.i] - car.d - car.long / 2
			if left > 60 + v * v / BRAKE then
				break
			end
			if m.house then
				car.school = if m.held > 0.6 then 2 else 1
			end
			local go = true
			if m.signal then
				local shows = Signals.state(now, m.major == true)
				local need = v * v / (2 * math.max(left, 0.1))
				go = shows == "Green" or (shows == "Yellow" and need > BRAKE * 1.2)
			end
			if left < 9 and v < 1 then
				m.held += dt
			end
			if m.stop then
				go = m.held > 1.4
			elseif m.house then
				go = m.held > ABOARD
			end
			if go and (m.stop or m.yield) then
				go = left < 45 and clear(car, m, things, if m.held > 25 then 4 else 7)
			end
			if go and left < 45 then
				m.passed = true
			elseif not go then
				local halt = left - 1.5
				local slow = if halt > 0.3 then -v * v / (2 * halt) else -HARD
				-- Coast up to the line, then brake as a person would
				if -slow > BRAKE * 0.55 or halt < 6 then
					pull = math.min(pull, slow)
				end
				if halt > 3 and v < 5 then
					pull = math.max(pull, math.min((5 - v) / 0.8, PULL)) -- creep up to it
					if room < GAP + 3 then
						pull = math.min(pull, -v / 0.4)
					end
				end
			end
			break
		end
		pull = math.clamp(pull, -HARD, PULL)
		car.v = math.max(0, v + pull * dt)
		if car.v < 0.15 and pull < 0.5 then
			car.v = 0
		end
		car.d += (v + car.v) / 2 * dt
		car.brake = pull < -1.8 or (car.v < 0.5 and pull <= 0.2)
		car.stuck = if car.v < 0.6 then car.stuck + dt else 0
		car.horn = what ~= nil
			and what.car == nil
			and not what.person
			and what.v < 0.5
			and room < 16
			and (math.abs(car.stuck - 5) < 0.3 or math.abs(car.stuck - 11) < 0.7)
		pose(car)
	end
end

-- Keep about `count` cars around the players, coming and going out of sight
function Flow.tend(flow: Flow, eyes: { Vector3 }, count: number, make: () -> Make)
	local function nearest(p: Vector3): number
		local best = 1e9
		for _, e in eyes do
			best = math.min(best, (e - p).Magnitude)
		end
		return best
	end
	for k = #flow.cars, 1, -1 do
		if
			nearest(flow.cars[k].position) > 1250
			or (flow.cars[k].stuck > 90 and nearest(flow.cars[k].position) > 500)
		then
			table.remove(flow.cars, k)
		end
	end
	for _ = 1, 40 do
		if #flow.cars >= count or #eyes == 0 then
			return
		end
		local s = Rng.pick(flow.dice, flow.starts)
		local far = nearest(s.at)
		if far > 620 and far < 1100 then
			local free = true
			for _, c in flow.cars do
				if (c.position - s.at).Magnitude < 110 then
					free = false
				end
			end
			if free then
				Flow.add(flow, s.lane, s.s, make())
			end
		end
	end
end

return Flow
