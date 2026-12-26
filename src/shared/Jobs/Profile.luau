--!strict
-- What is saved for a player. `read` accepts anything, so an old or broken save never locks someone out.
local Wear = require(script.Parent.Wear)

export type Owned = { kind: string, wear: Wear.State, fuel: number, colour: { number }, km: number }
export type Profile = {
	version: number,
	money: number,
	jobs: number, -- finished
	cars: { Owned },
	using: number,
	relaxed: boolean,
	met: { [string]: boolean }, -- first-time steps already seen
}

local Profile = {}
Profile.START = 250
Profile.MOST_CARS = 12
Profile.DEALER = {
	Hatchback = { price = 1400, level = 1 },
	Sedan = { price = 2600, level = 1 },
	Van = { price = 4200, level = 3 },
	Pickup = { price = 5400, level = 4 },
}

function Profile.new(): Profile
	return {
		version = 1,
		money = Profile.START,
		jobs = 0,
		cars = {
			{
				kind = "Hatchback",
				wear = Wear.barn(),
				fuel = 9,
				colour = { 74, 126, 129 },
				km = 301660,
			},
		},
		using = 1,
		relaxed = true,
		met = {},
	}
end

local function number(v: any, low: number, high: number, other: number): number
	return if type(v) == "number" and v == v then math.clamp(v, low, high) else other
end

function Profile.read(raw: any): Profile
	local p = Profile.new()
	if type(raw) ~= "table" then
		return p
	end
	p.money = math.floor(number(raw.money, 0, 1e9, p.money))
	p.jobs = math.floor(number(raw.jobs, 0, 1e7, 0))
	if type(raw.relaxed) == "boolean" then
		p.relaxed = raw.relaxed
	end
	if type(raw.met) == "table" then
		for k, v in raw.met do
			if type(k) == "string" and v == true then
				p.met[k] = true
			end
		end
	end
	if type(raw.cars) == "table" then
		local cars: { Owned } = {}
		for _, c in raw.cars do
			if type(c) == "table" and Profile.DEALER[c.kind] and #cars < Profile.MOST_CARS then
				local wear, from = Wear.barn(), if type(c.wear) == "table" then c.wear else {}
				for k, v in wear :: any do
					if type(v) == "number" then
						(wear :: any)[k] = number(from[k], 0, 1, v)
					elseif type(from[k]) == "boolean" then
						(wear :: any)[k] = from[k]
					end
				end
				local colour = if type(c.colour) == "table" then c.colour else {}
				table.insert(cars, {
					kind = c.kind,
					wear = wear,
					fuel = number(c.fuel, 0, 200, 9),
					colour = {
						number(colour[1], 0, 255, 92),
						number(colour[2], 0, 255, 18),
						number(colour[3], 0, 255, 26),
					},
					km = number(c.km, 0, 1e7, 0),
				})
			end
		end
		if #cars > 0 then
			p.cars = cars
		end
	end
	p.using = math.floor(number(raw.using, 1, #p.cars, 1))
	return p
end

-- Pay for work on a car. The price is always worked out here, never taken from the player.
function Profile.fix(p: Profile, id: string): (boolean, string)
	local car = p.cars[p.using]
	local price = Wear.price(car.wear, id)
	if not price or price <= 0 then
		return false, "That doesn't need doing."
	end
	if id == "battery" then
		price = math.min(price, p.money) -- without one there is no way to earn, so nobody is turned away
	end
	if p.money < price then
		return false, ("You need $%d for that."):format(price)
	end
	p.money -= price
	Wear.fix(car.wear, id)
	if id == "inspection" and not car.wear.inspected then
		return true, "It didn't pass."
	end
	return true, ("Paid $%d."):format(price)
end

function Profile.buy(p: Profile, kind: string, level: number): (boolean, string)
	local sale = (Profile.DEALER :: any)[kind]
	if not sale or level < sale.level then
		return false, "That one isn't for sale to you yet."
	elseif #p.cars >= Profile.MOST_CARS then
		return false, "Your barn is full."
	elseif p.money < sale.price then
		return false, ("You need $%d for that."):format(sale.price)
	end
	p.money -= sale.price
	table.insert(
		p.cars,
		{ kind = kind, wear = Wear.new(), fuel = 30, colour = { 190, 192, 194 }, km = 48000 }
	)
	p.using = #p.cars
	return true, "It's yours."
end

function Profile.sell(p: Profile, i: number): (boolean, string)
	local car = p.cars[i]
	if not car then
		return false, "You don't own that."
	elseif #p.cars == 1 then
		return false, "You can't sell your only car."
	end
	local value = Wear.value(car.wear, (Profile.DEALER :: any)[car.kind].price)
	p.money += value
	table.remove(p.cars, i)
	p.using = math.clamp(if i < p.using then p.using - 1 else p.using, 1, #p.cars)
	return true, ("Sold for $%d."):format(value)
end

return Profile
