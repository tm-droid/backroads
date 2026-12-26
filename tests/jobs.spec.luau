--!strict
return function(T: any)
	local Shared = script.Parent.Parent.src.shared
	local Work, Wear, Profile =
		require(Shared.Jobs.Work), require(Shared.Jobs.Wear), require(Shared.Jobs.Profile)
	local CLEAR = { rain = 0, snow = 0, night = false }
	-- Roblox's Random, near enough
	local function dice(seed: number): any
		local s = seed
		local function roll(): number
			s = (s * 48271) % 2147483647
			return s / 2147483647
		end
		return {
			NextInteger = function(_, a, b)
				return a + math.floor(roll() * (b - a + 1))
			end,
			NextNumber = function(_, a, b)
				return (a or 0) + roll() * ((b or 1) - (a or 0))
			end,
		}
	end
	local places = {}
	do
		local serves =
			{ "depot", "repair", "farm", "shop", "food", "rest", "office", "farm", "home", "home" }
		local r = dice(5)
		for i = 1, 50 do
			places[i] = {
				id = "p" .. i,
				name = "Place " .. i,
				serves = serves[(i - 1) % #serves + 1],
				area = "",
				x = r:NextNumber(-2000, 2000),
				z = r:NextNumber(-2000, 2000),
			}
		end
	end
	-- Drive a job honestly at a given average speed; returns the pay and the seconds
	local function work(job: any, pace: number): (any, number)
		local now, x, z = 1000, job.stops[1].x, job.stops[1].z
		for i, stop in job.stops do
			if i > 1 then
				now += Work.metres(x, z, stop.x, stop.z) / pace + 24
			end
			x, z = stop.x, stop.z
			T.eq(
				Work.arrive(job, x, z, 0, now),
				if i == #job.stops then "done" else "next",
				"stop " .. i
			)
		end
		return Work.pay(job), now - 1000
	end

	T.test("offers: three, all on real places, no stop twice", function()
		for seed = 1, 200 do
			local list = Work.offers(places, dice(seed), 100, "Pickup", CLEAR)
			T.eq(#list, 3)
			for _, job in list do
				local seen = {}
				for _, s in job.stops do
					T.ok(not seen[s.place], "same stop twice")
					seen[s.place] = true
				end
				T.ok(job.minutes > 1 and job.minutes < 20, job.kind .. " takes " .. job.minutes)
			end
		end
	end)
	T.test("a stop counts only if the car was driven there", function()
		local job = Work.offers(places, dice(9), 0, "Sedan", CLEAR)[1]
		local a, b = job.stops[1], job.stops[2]
		local straight = math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
		T.eq(Work.arrive(job, a.x, a.z, 0, 1000, 500), "next")
		T.eq(Work.arrive(job, b.x, b.z, 0, 5000, 505), "quick", "put there without driving")
		T.eq(
			Work.arrive(job, b.x, b.z, 0, 5000, 500 + straight),
			if #job.stops == 2 then "done" else "next"
		)
	end)
	T.test("a battery is always within reach", function()
		local p = Profile.new()
		p.money = 30
		T.ok(Profile.fix(p, "battery"))
		T.eq(p.money, 0)
		T.ok(Wear.starts(p.cars[1].wear))
		p = Profile.new()
		p.money = 0
		T.ok(Profile.fix(p, "battery"))
	end)
	T.test("towing needs the pickup and some experience", function()
		for _, case in { { 0, "Pickup" }, { 100, "Sedan" } } do
			for seed = 1, 50 do
				for _, job in
					Work.offers(places, dice(seed), case[1] :: number, case[2] :: string, CLEAR)
				do
					T.ok(job.kind ~= "tow")
				end
			end
		end
	end)
	T.test("every kind pays about the same for a minute's work", function()
		local rates = {}
		for _, kind in { "mail", "ride", "tow" } do
			local pay, minutes = 0, 0
			for seed = 1, 200 do
				local job = Work.make(kind, places, dice(seed), 1, CLEAR)
				if job then
					local p, seconds = work(job, 13)
					pay, minutes = pay + p.total, minutes + seconds / 60
				end
			end
			rates[kind] = pay / minutes
			print(("         %s: $%.1f a minute"):format(kind, rates[kind]))
			T.ok(rates[kind] > 13 and rates[kind] < 28, kind .. " pays " .. rates[kind])
		end
		T.ok(
			math.max(rates.mail, rates.ride, rates.tow)
					/ math.min(rates.mail, rates.ride, rates.tow)
				< 1.5,
			"one job beats the rest"
		)
	end)
	T.test("nothing for idling, for stopping short, or for being elsewhere", function()
		local job = Work.make("ride", places, dice(3), 1, CLEAR)
		T.eq(Work.pay(job).total, 0)
		T.eq(Work.arrive(job, job.stops[2].x, job.stops[2].z, 0, 10), "far")
		T.eq(Work.arrive(job, job.stops[1].x, job.stops[1].z, 5, 10), "moving")
		T.eq(Work.arrive(job, job.stops[1].x, job.stops[1].z, 0, 10), "next")
		T.eq(Work.pay(job).total, 0)
	end)
	T.test("jumping to the next stop is refused, and driving there still works after", function()
		local job = Work.make("ride", places, dice(3), 1, CLEAR)
		local a, b = job.stops[1], job.stops[2]
		Work.arrive(job, a.x, a.z, 0, 10)
		T.eq(Work.arrive(job, b.x, b.z, 0, 12), "quick")
		T.eq(job.at, 2)
		T.eq(Work.arrive(job, b.x, b.z, 0, 900), "done")
		T.eq(Work.arrive(job, b.x, b.z, 0, 901), "far", "can't finish twice")
	end)
	T.test("a rough or late job still pays the base", function()
		local job = Work.make("ride", places, dice(3), 1, CLEAR)
		Work.arrive(job, job.stops[1].x, job.stops[1].z, 0, 0)
		for _ = 1, 9 do
			Work.knock(job, 1)
		end
		Work.arrive(job, job.stops[2].x, job.stops[2].z, 0, 9999)
		local p = Work.pay(job)
		T.eq(p.care, 0)
		T.eq(p.quick, 0)
		T.eq(p.total, job.base)
		T.ok(p.base > 0)
	end)
	T.test("pay never falls with level", function()
		local last = 0
		for done = 0, 400 do
			local job = Work.make("mail", places, dice(7), Work.level(done), CLEAR)
			T.ok(job.base >= last)
			last = job.base
		end
	end)
	T.test("a crash never costs more than one job, however hard", function()
		for change = 0, 80, 2 do
			local w = Wear.new()
			Wear.hit(w, change)
			local bill = 0
			for _, part in Wear.parts do
				bill += Wear.price(w, part.id)
			end
			T.ok(bill <= Wear.CRASH_MOST + 2, "bill " .. bill)
		end
	end)
	T.test("the barn car: dead battery, fails inspection, and $250 gets it through", function()
		local p = Profile.new()
		local w = p.cars[1].wear
		T.ok(not Wear.starts(w))
		T.ok(#Wear.faults(w) >= 3)
		T.ok(Profile.fix(p, "battery"))
		T.ok(Wear.starts(w))
		local bill = Wear.price(w, "inspection")
		for _, id in Wear.faults(w) do
			bill += Wear.price(w, id)
		end
		print(
			"         left after the battery $" .. p.money .. ", still to pay for a pass $" .. bill
		)
		T.ok(bill > p.money, "nothing left to work for")
		T.ok(bill - p.money < 200, "too far off: " .. bill - p.money)
	end)
	T.test("wear costs less than a fifth of what the driving earns", function()
		local w = Wear.new()
		-- An hour's work: about 40 km
		Wear.drive(w, 40, 1.2, 0.12, 0.2)
		local bill = 0
		for _, part in Wear.parts do
			bill += Wear.price(w, part.id)
		end
		print("         an hour wears out $" .. bill)
		T.ok(bill > 5 and bill < 0.2 * 60 * Work.RATE)
	end)
	T.test("prices come from us, and money never goes below zero", function()
		local p = Profile.new()
		p.money = 10
		T.ok(not Profile.fix(p, "brakes"))
		T.ok(not Profile.fix(p, "nonsense"))
		T.ok(not Profile.buy(p, "Rocket", 99))
		T.ok(not Profile.buy(p, "Pickup", 99))
		T.eq(p.money, 10)
		T.ok(not Profile.sell(p, 1), "sold the only car")
	end)
	T.test("buying and selling again always loses money", function()
		local p = Profile.new()
		p.money = 10000
		T.ok(Profile.buy(p, "Pickup", 5))
		T.eq(p.using, 2)
		T.ok(Profile.sell(p, 2))
		T.ok(p.money < 10000)
		T.eq(p.using, 1)
	end)
	T.test("a save written out and read back is the same", function()
		local p = Profile.new()
		p.money = 9000
		p.jobs = 37
		T.ok(Profile.buy(p, "Pickup", 5))
		T.ok(Profile.fix(p, "wash") or true)
		p.cars[2].km, p.cars[2].fuel, p.cars[1].wear.tyres = 48123, 41.5, 0.22
		p.relaxed, p.met.map = false, true
		-- Through text, as the real store does
		local serde = require("@lune/serde")
		local again = Profile.read(serde.decode("json", serde.encode("json", p)))
		T.eq(serde.encode("json", again), serde.encode("json", p))
	end)
	T.test("a broken save still loads", function()
		for _, raw in
			{
				5,
				"x",
				{},
				{ money = 0 / 0, cars = { 1, { kind = "Rocket" } } },
				{ cars = { { kind = "Pickup", wear = { brakes = -9 } } }, using = 44 },
			} :: { any }
		do
			local p = Profile.read(raw)
			T.ok(p.money == p.money and #p.cars >= 1 and p.cars[p.using] ~= nil)
		end
		local p = Profile.read(Profile.new())
		T.eq(p.cars[1].wear.brakes, Wear.barn().brakes)
	end)
end
