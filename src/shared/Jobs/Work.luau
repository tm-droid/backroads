--!strict
--[[
Jobs: what is on offer, what comes next, and what it pays. Plain rules; the server runs them and tells the player.
Pay is for finished work only, never for time. Being late or rough costs the bonus, never the base.
Distances are metres.
]]
export type Place = { id: string, name: string, serves: string, area: string, x: number, z: number }
export type Stop = { place: string, name: string, x: number, z: number, act: string } -- act: load, drop, pick, set
export type Job = {
	id: number,
	kind: string,
	title: string,
	note: string,
	stops: { Stop },
	at: number, -- the stop we are heading for
	metres: number, -- road length of the whole job, roughly
	minutes: number, -- how long it should take
	base: number,
	care: number, -- 1 is perfect: parcels unbroken, passenger comfortable
	hurry: number?, -- seconds for the quick bonus, if there is one
	began: number?,
	left: number?, -- when the last stop was finished
	mark: number?, -- metres the car had been driven by then
}
export type Weather = { rain: number, snow: number, night: boolean }

local Work = {}
Work.RATE = 13 -- dollars for each expected minute
Work.ROADS = 1.3 -- roads are about this much longer than a straight line
Work.PACE = 13 -- m/s, an honest average with stops
Work.FASTEST = 45 -- m/s; nobody covers a leg quicker than this
Work.LEAST = 0.6 -- of the straight line between two stops must really have been driven
Work.REACH = 16 -- how near the car must be to a stop
Work.LEVELS = 12

local HOME = {
	farm = true,
	rest = true,
	office = true,
	shop = true,
	food = true,
	school = true,
	home = true,
}
local FROM =
	{ mail = { depot = true }, ride = HOME, tow = { rest = true, farm = true, home = true } }

function Work.metres(ax: number, az: number, bx: number, bz: number): number
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2) * Work.ROADS
end

-- Level from finished jobs: quick at first, slower later
function Work.level(done: number): number
	return math.min(Work.LEVELS, 1 + math.floor(math.sqrt(done / 2)))
end

local function pick(list: { Place }, random: Random, ok: (Place) -> boolean): Place?
	local fit = {}
	for _, p in list do
		if ok(p) then
			table.insert(fit, p)
		end
	end
	return if #fit > 0 then fit[random:NextInteger(1, #fit)] else nil
end

local function stop(p: Place, act: string): Stop
	return { place = p.id, name = p.name, x = p.x, z = p.z, act = act }
end

local function far(a: Place, low: number, high: number): (Place) -> boolean
	return function(b)
		local d = Work.metres(a.x, a.z, b.x, b.z)
		return b.id ~= a.id and d >= low and d <= high
	end
end

local PEOPLE = {
	"Mrs. Harlan",
	"Dale",
	"Ruth",
	"Mr. Okafor",
	"Tess",
	"Walt",
	"Priya",
	"Old Joe",
	"Marisol",
	"Ben",
}

local function mail(places: { Place }, random: Random): ({ Stop }?, string, string)
	local from = pick(places, random, function(p)
		return p.serves == "depot"
	end)
	if not from then
		return nil, "", ""
	end
	local stops, here = { stop(from, "load") }, from
	local used = { [from.id] = true }
	for _ = 1, random:NextInteger(5, 7) do
		-- Go to somewhere near, so the round reads as a round
		local best: Place?, least = nil, math.huge
		for _, p in places do
			local d = Work.metres(here.x, here.z, p.x, p.z) * random:NextNumber(0.6, 1.4)
			if not used[p.id] and HOME[p.serves] and d > 260 and d < least then
				best, least = p, d
			end
		end
		if best then
			used[best.id] = true
			table.insert(stops, stop(best, "drop"))
			here = best
		end
	end
	return if #stops >= 4 then stops else nil,
		"Mail round from " .. from.name,
		"Keep the parcels in one piece."
end

local function ride(places: { Place }, random: Random): ({ Stop }?, string, string)
	local from = pick(places, random, function(p)
		return FROM.ride[p.serves] == true
	end)
	local to = from and pick(places, random, far(from, 700, 4200))
	if not from or not to then
		return nil, "", ""
	end
	local who = PEOPLE[random:NextInteger(1, #PEOPLE)]
	return { stop(from, "pick"), stop(to, "set") },
		"Drive " .. who .. " to " .. to.name,
		"Drive smoothly and they tip."
end

local function tow(places: { Place }, random: Random): ({ Stop }?, string, string)
	local garage = pick(places, random, function(p)
		return p.serves == "repair"
	end)
	local wreck = garage
		and pick(places, random, function(p)
			return FROM.tow[p.serves] == true and far(garage :: Place, 900, 6000)(p)
		end)
	if not garage or not wreck then
		return nil, "", ""
	end
	return { stop(wreck, "load"), stop(garage, "drop") },
		"Broken-down car near " .. wreck.name,
		"Tow it back without adding dents."
end

Work.kinds = {
	mail = { name = "Mail and parcels", level = 1, call = 10, make = mail, bonus = 0.35 },
	ride = { name = "Rides", level = 1, call = 6, make = ride, bonus = 0.45 },
	tow = {
		name = "Tow and recovery",
		level = 4,
		call = 16,
		make = tow,
		bonus = 0.35,
		needs = "Pickup",
	},
}

local serial = 0
function Work.make(
	kind: string,
	places: { Place },
	random: Random,
	level: number,
	weather: Weather
): Job?
	local rules = (Work.kinds :: any)[kind]
	local stops, title, note = rules.make(places, random)
	if not stops then
		return nil
	end
	local metres = 0
	for i = 2, #stops do
		metres += Work.metres(stops[i - 1].x, stops[i - 1].z, stops[i].x, stops[i].z)
	end
	local minutes = metres / Work.PACE / 60 + #stops * 0.4
	local rate = Work.RATE * (1 + 0.05 * (level - 1))
	rate *= 1 + 0.15 * weather.rain + 0.4 * weather.snow + (if weather.night then 0.15 else 0)
	serial += 1
	return {
		id = serial,
		kind = kind,
		title = title,
		note = note,
		stops = stops,
		at = 1,
		metres = metres,
		minutes = minutes,
		base = math.floor(rules.call + minutes * rate + 0.5),
		care = 1,
		hurry = if kind == "ride" and random:NextNumber() < 0.35 then metres / 15.5 + 40 else nil,
	}
end

-- Three to choose from, of different kinds where there are enough
function Work.offers(
	places: { Place },
	random: Random,
	done: number,
	vehicle: string,
	weather: Weather
): { Job }
	local level, kinds = Work.level(done), {}
	for _, kind in { "mail", "ride", "tow" } do
		local rules = (Work.kinds :: any)[kind]
		if level >= rules.level and (rules.needs == nil or rules.needs == vehicle) then
			table.insert(kinds, kind)
		end
	end
	local list, seen = {}, {}
	for i = 1, 3 do
		for _ = 1, 6 do -- try for something not already on the board
			local job = Work.make(kinds[(i - 1) % #kinds + 1], places, random, level, weather)
			if job and not seen[job.title] then
				seen[job.title] = true
				table.insert(list, job)
				break
			end
		end
	end
	return list
end

-- The car took a knock (0 to 1), or was thrown about (m/s2 past what is comfortable, over dt seconds)
function Work.knock(job: Job, hard: number)
	if job.at > 1 then
		job.care = math.max(0, job.care - hard * 0.8)
	end
end
function Work.sway(job: Job, push: number, dt: number)
	if job.kind == "ride" and job.at > 1 and push > 3.4 then
		job.care = math.max(0, job.care - (push - 3.4) * 0.03 * dt)
	end
end

--[[
The player says they are at the stop. x, z and speed are the server's own readings.
Returns "next", "done", or why not: "far", "moving", "quick" (no car covers it that fast).
]]
function Work.arrive(
	job: Job,
	x: number,
	z: number,
	speed: number,
	now: number,
	driven: number?
): string
	local goal = job.stops[job.at]
	if not goal then
		return "far"
	end
	if (goal.x - x) ^ 2 + (goal.z - z) ^ 2 > Work.REACH ^ 2 then
		return "far"
	elseif speed > 0.7 then
		return "moving"
	end
	local before = job.stops[job.at - 1]
	if before and job.left then
		local straight = math.sqrt((goal.x - before.x) ^ 2 + (goal.z - before.z) ^ 2)
		if now - job.left < (straight - 2 * Work.REACH) / Work.FASTEST then
			return "quick"
		end
		if driven and job.mark and driven - job.mark < Work.LEAST * (straight - 2 * Work.REACH) then
			return "quick"
		end
	end
	job.began = job.began or now
	job.left, job.mark = now, driven
	job.at += 1
	return if job.at > #job.stops then "done" else "next"
end

export type Pay = { base: number, care: number, quick: number, total: number }
function Work.pay(job: Job): Pay
	if job.at <= #job.stops then
		return { base = 0, care = 0, quick = 0, total = 0 }
	end
	local rules = (Work.kinds :: any)[job.kind]
	local care = math.floor(job.base * rules.bonus * math.clamp((job.care - 0.4) / 0.6, 0, 1) + 0.5)
	local took = (job.left or 0) - (job.began or 0)
	local quick = if job.hurry and took <= job.hurry then math.floor(job.base * 0.25 + 0.5) else 0
	return { base = job.base, care = care, quick = quick, total = job.base + care + quick }
end

return Work
