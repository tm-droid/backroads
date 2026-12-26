--!strict
-- How worn a car is, what that does to the way it drives, and what putting it right costs.
-- Every part runs from 1 (new) to 0 (finished). Nothing is ever lost for good.
export type State = {
	battery: number,
	tyres: number,
	brakes: number,
	engine: number,
	exhaust: number,
	springs: number,
	body: number,
	dirt: number, -- 0 clean, 1 filthy
	winter: boolean, -- winter tyres on
	inspected: boolean,
}
type Part = { id: string, name: string, new: number, life: number, fault: string }

local Wear = {}

-- new: dollars for a new one. life: km in the game before it is finished (a game km stands for about 60 real ones).
Wear.parts = {
	{
		id = "battery",
		name = "Battery",
		new = 60,
		life = 1400,
		fault = "Too weak to turn the engine over",
	},
	{ id = "tyres", name = "Tires", new = 180, life = 500, fault = "Low tread, slides in the wet" },
	{
		id = "brakes",
		name = "Brakes",
		new = 120,
		life = 420,
		fault = "Squeals and takes longer to stop",
	},
	{
		id = "engine",
		name = "Engine tune-up",
		new = 240,
		life = 900,
		fault = "Down on power and rough at idle",
	},
	{ id = "exhaust", name = "Muffler", new = 90, life = 800, fault = "Loud, with a hole in it" },
	{
		id = "springs",
		name = "Shocks and springs",
		new = 210,
		life = 1000,
		fault = "Clunks and wallows over bumps",
	},
	{ id = "body", name = "Bodywork", new = 320, life = math.huge, fault = "Dents and scrapes" },
} :: { Part }
Wear.INSPECTION, Wear.WINTER, Wear.WASH = 20, 220, 6
Wear.PASS = 0.35 -- the least an inspector accepts
Wear.CRASH_MOST = 90 -- one crash never costs more than about one job's pay

local byId: { [string]: Part } = {}
for _, part in Wear.parts do
	byId[part.id] = part
end

function Wear.new(): State
	return {
		battery = 1,
		tyres = 1,
		brakes = 1,
		engine = 1,
		exhaust = 1,
		springs = 1,
		body = 1,
		dirt = 0,
		winter = false,
		inspected = true,
	}
end

-- The car every player starts with, found in a barn
function Wear.barn(): State
	return {
		battery = 0,
		tyres = 0.3,
		brakes = 0.18,
		engine = 0.55,
		exhaust = 0.2,
		springs = 0.45,
		body = 0.5,
		dirt = 0.9,
		winter = false,
		inspected = false,
	}
end

-- surface: how rough the road was, 1 for tarmac. braking: share of the time on the brakes.
function Wear.drive(w: State, km: number, rough: number, braking: number, wet: number)
	for _, part in Wear.parts do
		local by = km / part.life
		if part.id == "brakes" then
			by *= 0.4 + 5 * braking
		elseif part.id == "tyres" or part.id == "springs" then
			by *= rough
		end
		local s = w :: any
		s[part.id] = math.max(0, s[part.id] - by)
	end
	w.dirt = math.min(1, w.dirt + km * (0.006 + 0.03 * (rough - 1) + 0.02 * wet))
end

-- change: how much speed the hit took off, in m/s. Returns how hard it was, 0 to 1.
function Wear.hit(w: State, change: number): number
	local hard = math.clamp((change - 2.5) / 14, 0, 1)
	if hard > 0 then
		w.body = math.max(0, w.body - hard * Wear.CRASH_MOST / byId.body.new * 0.8)
		w.springs = math.max(0, w.springs - hard * Wear.CRASH_MOST / byId.springs.new * 0.2)
	end
	return hard
end

-- What Car.step takes. Even a finished part still gets you home.
function Wear.condition(w: State): { engine: number, brakes: number, tyres: number }
	return { engine = w.engine, brakes = w.brakes, tyres = w.tyres }
end

function Wear.starts(w: State): boolean
	return w.battery > 0.04
end

function Wear.price(w: State, id: string): number?
	local part = byId[id]
	if part then
		return math.ceil(part.new * (1 - (w :: any)[id]))
	elseif id == "wash" then
		return if w.dirt > 0.05 then Wear.WASH else 0
	elseif id == "winter" then
		return if w.winter then 0 else Wear.WINTER
	elseif id == "inspection" then
		return if w.inspected then 0 else Wear.INSPECTION
	end
	return nil
end

-- What would stop it passing
function Wear.faults(w: State): { string }
	local list = {}
	for _, part in Wear.parts do
		if part.id ~= "body" and (w :: any)[part.id] < Wear.PASS then
			table.insert(list, part.id)
		end
	end
	return list
end

-- Do the work. Returns false and changes nothing if it makes no sense. An inspection can fail; it is still paid for.
function Wear.fix(w: State, id: string): boolean
	if (Wear.price(w, id) or 0) <= 0 then
		return false
	end
	if byId[id] then
		(w :: any)[id] = 1
	elseif id == "wash" then
		w.dirt = 0
	elseif id == "winter" then
		w.winter = true
	else
		w.inspected = #Wear.faults(w) == 0
	end
	return true
end

function Wear.describe(id: string): (string, string)
	local part = byId[id]
	return part.name, part.fault
end

-- What a dealer gives for the car, from its price new
function Wear.value(w: State, price: number): number
	local missing = 0
	for _, part in Wear.parts do
		missing += part.new * (1 - (w :: any)[part.id])
	end
	return math.max(math.floor(price * 0.12), math.floor(price * 0.75 - missing * 0.9))
end

return Wear
