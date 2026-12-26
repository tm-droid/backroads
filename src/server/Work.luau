--!strict
--[[
Runs jobs, money, wear and the garage for every player. The player only ever asks; all prices, stops and pay are ours.
Player to server: ("board"), ("take", id), ("quit"), ("here"), ("fix", what), ("fuel"), ("buy", kind), ("sell", i),
("use", i), ("relaxed", on). Server to player: ("state", table) and ("offers", list).
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage.Shared
local County = require(Shared.County)
local Roads = require(Shared.County.Roads)
local Net = require(Shared.Net)
local Profile = require(Shared.Jobs.Profile)
local Rig = require(Shared.Drive.Rig)
local Rules = require(Shared.Jobs.Work)
local Chassis = require(Shared.Drive.Chassis)
local Load = require(script.Parent.Load)
local Saves = require(script.Parent.Saves)
local Specs = require(Shared.Drive.Specs)
local Vehicles = require(script.Parent.Vehicles)
local Wear = require(Shared.Jobs.Wear)

local Work = {}
local M = Rig.STUD
local FUEL = 0.95 -- dollars a litre
local CAN = 15 -- dollars for a can brought out to you
local TOW = 25 -- dollars to be pulled out of a ditch
local ROUGH = { Tarmac = 1, Concrete = 1, Gravel = 1.5, Dirt = 1.7, Grass = 1.9, Ice = 1 }

type Session = {
	helped: number?, -- when a wrecker last came
	player: Player,
	profile: Profile.Profile,
	saved: boolean,
	job: Rules.Job?,
	offers: { Rules.Job },
	asked: number,
	sway: number,
	random: Random,
}
local sessions: { [Player]: Session } = {}
Work.sessions = sessions

local places: { Rules.Place } = {}
local spots: { [string]: Vector3 } = {}
for _, site in County.load().sites do
	spots[site.id] = Vector3.new(site.stop.x, site.stop.y, site.stop.z)
	table.insert(places, {
		id = site.id,
		name = site.name,
		serves = site.serves,
		area = site.area,
		x = site.stop.x * M,
		z = site.stop.z * M,
	})
end

local function weather(): Rules.Weather
	local clock = workspace:GetAttribute("Clock") or 12
	return {
		rain = workspace:GetAttribute("Wet") or 0,
		snow = workspace:GetAttribute("Snow") or 0,
		night = clock < 6 or clock > 19,
	}
end

-- What the car's own attributes say about its condition, for the driver's physics and everyone's eyes
local function dress(s: Session)
	local record = Vehicles.owned(s.player)
	local car = s.profile.cars[s.profile.using]
	if not record then
		return
	end
	local model, c = record.model, Wear.condition(car.wear)
	model:SetAttribute("Engine", c.engine)
	model:SetAttribute("Brakes", c.brakes)
	model:SetAttribute("Tyres", c.tyres)
	model:SetAttribute("Winter", car.wear.winter)
	model:SetAttribute("Exhaust", car.wear.exhaust)
	model:SetAttribute("Springs", car.wear.springs)
	model:SetAttribute("Body", car.wear.body)
	model:SetAttribute("Dirt", car.wear.dirt)
	model:SetAttribute("Flat", not Wear.starts(car.wear))
	model:SetAttribute("Km", car.km)
end

local function describe(job: Rules.Job): any
	return {
		id = job.id,
		kind = job.kind,
		title = job.title,
		note = job.note,
		minutes = job.minutes,
		pay = job.base,
		stops = #job.stops,
		hurry = job.hurry ~= nil,
	}
end

function Work.tell(s: Session)
	local p, job = s.profile, s.job
	local car = p.cars[p.using]
	local shop = {}
	for _, part in Wear.parts do
		local name, fault = Wear.describe(part.id)
		local left = (car.wear :: any)[part.id]
		table.insert(shop, {
			id = part.id,
			name = name,
			left = left,
			price = Wear.price(car.wear, part.id),
			fault = if left < Wear.PASS then fault else nil,
		})
	end
	for id, name in { inspection = "County inspection", winter = "Winter tires", wash = "Wash" } do
		table.insert(shop, { id = id, name = name, price = Wear.price(car.wear, id) })
	end
	local goal = job and job.stops[job.at]
	Net.Jobs:FireClient(s.player, "state", {
		money = p.money,
		level = Rules.level(p.jobs),
		jobs = p.jobs,
		saved = s.saved,
		using = p.using,
		cars = p.cars,
		relaxed = p.relaxed,
		shop = shop,
		job = if job and goal
			then {
				title = job.title,
				note = job.note,
				at = job.at,
				stops = #job.stops,
				care = job.care,
				act = goal.act,
				name = goal.name,
				spot = spots[goal.place],
				hurry = if job.hurry and job.began then job.began + job.hurry - os.clock() else nil,
			}
			else nil,
	})
end

local function say(s: Session, text: string)
	Net.Notice:FireClient(s.player, text)
end

-- The bus carries a camera on its stop arm. Never more than the player has
local TICKET = 40
function Work.ticket(player: Player)
	local s = Work.sessions[player]
	if not s then
		return
	end
	local due = math.min(TICKET, s.profile.money)
	s.profile.money -= due
	say(
		s,
		if due > 0
			then `You passed a school bus with its red lights on. The camera on it cost you ${due}.`
			else "You passed a school bus with its red lights on. Stop for it, from both sides."
	)
	Work.tell(s)
end

-- The car a player is driving right now, if it is theirs, and where it is
local function driving(s: Session): (Vehicles.Record?, Vector3)
	local record, seat = Vehicles.of(s.player)
	if record and seat == 1 then
		return record, record.root.Position
	end
	return nil, Vector3.zero
end

-- Is the player at a place of this kind?
local function near(s: Session, serves: string): boolean
	local character = s.player.Character
	local root = character and character.PrimaryPart
	if not root then
		return false
	end
	for _, p in places do
		if p.serves == serves and (spots[p.id] - root.Position).Magnitude * M < 30 then
			return true
		end
	end
	return false
end

local Do: { [string]: (Session, any) -> () } = {}
function Do.board(s)
	if s.job then
		return
	end
	-- The same three stay up for a while, so asking again is no way to fish for a better one
	if os.clock() - s.asked > 90 then
		s.asked = os.clock()
		local kind = s.profile.cars[s.profile.using].kind
		s.offers = Rules.offers(places, s.random, s.profile.jobs, kind, weather())
	end
	local list = {}
	for _, job in s.offers do
		table.insert(list, describe(job))
	end
	Net.Jobs:FireClient(s.player, "offers", list)
end
function Do.take(s, id)
	for i, job in s.offers do
		if job.id == id and not s.job then
			s.job = job
			table.remove(s.offers, i)
			Load.show(s.player, job)
			Work.tell(s)
			return
		end
	end
end
function Do.quit(s)
	if s.job then
		s.job = nil
		Load.show(s.player, nil)
		say(s, "Job dropped. No harm done.")
		Work.tell(s)
	end
end
function Do.here(s)
	local job = s.job
	local record, at = driving(s)
	if not job or not record then
		return
	end
	local speed = record.root.AssemblyLinearVelocity.Magnitude * M
	local result = Rules.arrive(job, at.X * M, at.Z * M, speed, os.clock(), record.driven)
	if result == "moving" then
		say(s, "Stop the car first.")
	elseif result == "quick" then
		-- Could be a very laggy player, so no blame and no ban: just no progress yet
		warn(("%s reached a stop too quickly"):format(s.player.Name))
		say(s, "Give it a moment, then try again.")
	elseif result == "next" then
		Load.show(s.player, job)
	elseif result == "done" then
		local pay = Rules.pay(job)
		s.profile.money += pay.total
		s.profile.jobs += 1
		s.job, s.asked = nil, -1e9 -- a finished job puts new ones up
		Load.show(s.player, nil, job)
		local extra = if pay.care > 0
			then (", $%d of it for careful driving"):format(pay.care)
			else ""
		say(s, ("Paid $%d%s."):format(pay.total, extra))
	end
	Work.tell(s)
end
function Do.fix(s, what)
	if type(what) ~= "string" then
		return
	end
	-- The battery is done at home in the barn with your own hands; the rest needs a garage
	if what ~= "battery" and not near(s, "repair") then
		return say(s, "You need to be at a garage for that.")
	end
	local _, text = Profile.fix(s.profile, what)
	dress(s)
	say(s, text)
	Work.tell(s)
end
function Do.fuel(s)
	local record = driving(s)
	if not record or not near(s, "fuel") then
		return say(s, "Pull up at the pumps first.")
	end
	local want = Specs[record.kind].tank - record.fuel
	local litres = math.min(want, s.profile.money / FUEL)
	if litres < 0.5 then
		return say(s, if want < 0.5 then "The tank is full." else "You can't afford any fuel.")
	end
	local price = math.min(s.profile.money, math.ceil(litres * FUEL))
	s.profile.money -= price
	Vehicles.fill(record, record.fuel + litres)
	say(s, ("%.1f gallons, $%d."):format(litres / 3.785, price))
	Work.tell(s)
end
-- Run dry on the road: someone brings a can. Never refused, so that nobody is stuck for good
function Do.can(s)
	local record = driving(s)
	if not record or record.fuel > 0.6 or not record.root then
		return
	end
	if record.root.AssemblyLinearVelocity.Magnitude * M > 1 then
		return say(s, "Stop the car first.")
	end
	local price = math.min(s.profile.money, CAN)
	s.profile.money -= price
	Vehicles.fill(record, record.fuel + 7.5)
	say(s, ("Someone from the station brought you two gallons. $%d."):format(price))
	Work.tell(s)
end
-- In a ditch or on its side: a wrecker sets the car on the nearest road. Never refused either
-- Put a car in the right-hand lane of the nearest road; false if there is none
local function upright(s: Session, record: any): boolean
	local root = record.root
	local best, along, least = nil, 0, math.huge
	for _, road in County.load().roads do
		if Roads.part(road, 0).class ~= "ramp" then
			local at = Roads.project(road, root.Position.X, root.Position.Z)
			local x, z = Roads.point(road, at, 0)
			local far = (Vector3.new(x, 0, z) - root.Position * Vector3.new(1, 0, 1)).Magnitude
			if far < least then
				best, along, least = road, at, far
			end
		end
	end
	if not best then
		return false
	end
	-- Clear of the junctions at its ends, in the right-hand lane for the way the car was pointing
	along = math.clamp(along, math.min(60, best.len / 2), math.max(best.len - 60, best.len / 2))
	local _, _, hx, hz = Roads.at(best, along)
	local ahead = Vector3.new(hx, 0, hz)
	local way = if root.CFrame.LookVector:Dot(ahead) >= 0 then 1 else -1
	local side = way * (Roads.read(best, best.med, along) + Roads.read(best, best.line, along)) / 2
	local x, z = Roads.point(best, along, side)
	local at = Vector3.new(x, Roads.surface(best, along, side) + 0.4, z)
	root:SetNetworkOwner(nil)
	root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	-- Held still until the driver's computer has it: nothing on this side carries its wheels meanwhile
	root.Anchored = true
	root.CFrame = CFrame.lookAlong(at, ahead * way) * Rig.centre(Specs[record.kind])
	task.delay(0.3, function()
		local now, seat = Vehicles.of(s.player)
		if root.Parent and now == record and seat == 1 then
			root.Anchored = false
			root:SetNetworkOwner(s.player)
		end
	end)
	return true
end
function Do.rescue(s)
	local record = driving(s)
	if not record or os.clock() - (s.helped or 0) < 10 then
		return
	end
	if record.root.AssemblyLinearVelocity.Magnitude * M > 2.5 then
		return say(s, "Stop the car first.")
	end
	s.helped = os.clock()
	if not upright(s, record) then
		return
	end
	local price = math.min(s.profile.money, TOW)
	s.profile.money -= price
	say(s, ("The wrecker pulled you back onto the road. $%d."):format(price))
	Work.tell(s)
end
function Do.relaxed(s, on)
	if type(on) == "boolean" then
		s.profile.relaxed = on
	end
end

-- Put the chosen car where the last one stood
local function swap(s: Session)
	local record = Vehicles.owned(s.player)
	if record then
		local at = record.root.CFrame * Rig.centre(Specs[record.kind]):Inverse()
		Vehicles.remove(record.model)
		Work.car(s.player, at)
	end
	Work.tell(s)
end
-- Cars change places only between jobs, with the old one standing empty
local function ready(s: Session): boolean
	local record = Vehicles.owned(s.player)
	if s.job then
		say(s, "Finish the job first, or drop it.")
		return false
	elseif record and (not record.root.Anchored or Vehicles.driver(record)) then
		say(s, "Park and get out first.")
		return false
	end
	return true
end
function Do.use(s, i)
	if type(i) == "number" and s.profile.cars[i] and i ~= s.profile.using and ready(s) then
		s.profile.using = i
		swap(s)
	end
end
function Do.buy(s, kind)
	local shelf = game:GetService("ReplicatedStorage"):FindFirstChild("Models")
	if type(kind) == "string" and shelf and shelf:FindFirstChild(kind) and ready(s) then
		local ok, text = Profile.buy(s.profile, kind, Rules.level(s.profile.jobs))
		say(s, text)
		if ok then
			swap(s)
		end
	end
end
function Do.sell(s, i)
	if type(i) == "number" and ready(s) then
		local current = i == s.profile.using
		local ok, text = Profile.sell(s.profile, i)
		say(s, text)
		if ok and current then
			swap(s)
		else
			Work.tell(s)
		end
	end
end

Net.Jobs.OnServerEvent:Connect(function(player, what, value)
	local s = sessions[player]
	local act = type(what) == "string" and Do[what]
	if s and act then
		act(s, value)
	end
end)

-- Make the player's chosen car, in the state they left it
function Work.car(player: Player, at: CFrame): Model
	local s = sessions[player]
	local car = s.profile.cars[s.profile.using]
	local c = car.colour
	local model = Vehicles.spawn(car.kind, at, player, Color3.fromRGB(c[1], c[2], c[3]))
	local record = Vehicles.record(model) :: Vehicles.Record
	Vehicles.fill(record, math.min(car.fuel, Specs[car.kind].tank))
	dress(s)
	return model
end

-- The same car, brought to another place, with whatever it carries
function Work.bring(player: Player, at: CFrame)
	local s, old = sessions[player], Vehicles.owned(player)
	if not s or not old then
		return
	end
	local driven, seen = old.driven, old.seen
	Vehicles.remove(old.model)
	local record = Vehicles.record(Work.car(player, at)) :: Vehicles.Record
	record.driven, record.seen = driven, seen
	Load.show(player, s.job)
end

function Work.join(player: Player): Session?
	local profile, saved = Saves.load(player)
	if player.Parent == nil then
		Saves.leave(player)
		return nil
	end
	local s: Session = {
		player = player,
		profile = profile,
		saved = saved,
		job = nil,
		offers = {},
		asked = -1e9,
		sway = 0,
		random = Random.new(),
	}
	sessions[player] = s
	Work.tell(s)
	if not saved and not RunService:IsStudio() then
		say(
			s,
			"Your save could not be reached, so this visit will not be kept. Joining again may help."
		)
	end
	return s
end

Players.PlayerRemoving:Connect(function(player)
	if sessions[player] then
		sessions[player] = nil
		Load.leave(player)
		Saves.leave(player)
	end
end)

local function ownerOf(record: Vehicles.Record): Session?
	local driver = Vehicles.driver(record)
	return if driver and driver == record.owner then sessions[driver] else nil
end
Vehicles.onKnock = function(record, change)
	local s = ownerOf(record)
	if s then
		local hard = Wear.hit(s.profile.cars[s.profile.using].wear, change)
		if hard > 0 then
			if s.job then
				Rules.knock(s.job, hard)
			end
			dress(s)
			Work.tell(s)
		end
	end
end
Vehicles.onSway = function(record, push, dt)
	local s = ownerOf(record)
	if s and s.job then
		-- What we see of a player's car is jerky, so take a running average
		s.sway += (push - s.sway) * (1 - math.exp(-2.5 * dt))
		Rules.sway(s.job, s.sway, dt)
	end
end

-- A hard enough shove can push a car through the ground. With no ground left under it, it goes back on the road, free
task.spawn(function()
	local rule = RaycastParams.new()
	rule.FilterType = Enum.RaycastFilterType.Exclude
	while true do
		task.wait(0.5)
		for _, s in sessions do
			local record = Vehicles.owned(s.player)
			if record and not record.root.Anchored then
				rule.FilterDescendantsInstances = { record.model, s.player.Character :: any }
				local from = record.root.Position
				if not workspace:Raycast(from, Vector3.new(0, -150, 0), rule) then
					warn(
						("a car fell through the ground at %d, %d, %d"):format(
							from.X,
							from.Y,
							from.Z
						)
					)
					upright(s, record)
				end
			end
		end
	end
end)

-- Wear goes by distance, worked out from what the server saw the car do
local since = 0
local under = RaycastParams.new()
under.FilterType = Enum.RaycastFilterType.Exclude
under.RespectCanCollide = true
RunService.Heartbeat:Connect(function(dt)
	since += dt
	if since < 2 then
		return
	end
	since = 0
	for _, s in sessions do
		local record = Vehicles.owned(s.player)
		if record then
			local metres = record.driven - record.seen
			local car = s.profile.cars[s.profile.using]
			car.fuel = record.fuel
			if metres > 5 then
				under.FilterDescendantsInstances = { record.model, s.player.Character :: any }
				local hit = workspace:Raycast(record.root.Position, Vector3.new(0, -14, 0), under)
				local surface = if hit then Chassis.surfaceOf(hit) else "Tarmac"
				local wet = workspace:GetAttribute("Wet") or 0
				Wear.drive(
					car.wear,
					metres / 1000,
					ROUGH[surface] or 1.5,
					record.braking / metres,
					wet
				)
				car.km += metres / 1000
				record.seen, record.braking = record.driven, 0
				dress(s)
			end
		end
	end
end)

return Work
