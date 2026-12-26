--!strict
-- Studio only: lets the test tools seat a player, change the car and set the weather.
local Players = game:GetService("Players")
local Vehicles = require(script.Parent.Vehicles)
local Weather = require(script.Parent.Weather)
local Work = require(script.Parent.Work)

local Do: { [string]: (Player, ...any) -> any } = {}

function Do.sit(player, i: number?)
	local record = Vehicles.owned(player)
	if record then
		record.seats[i or 1]:Sit((player.Character :: Model):WaitForChild("Humanoid") :: Humanoid)
	end
	return record ~= nil
end
function Do.car(player, kind, at, colour)
	local record = Vehicles.owned(player)
	if record then
		Vehicles.remove(record.model)
	end
	Vehicles.spawn(kind, at, player, colour):SetAttribute("Flat", false)
end
-- Set the player down on a road, in the lane that runs with (1) or against (-1) its direction, seated in a fresh car
function Do.put(player, kind, id, along, way, colour)
	local County = require(game:GetService("ReplicatedStorage").Shared.County)
	local Roads = require(game:GetService("ReplicatedStorage").Shared.County.Roads)
	for _, road in County.load().roads do
		if road.id == id then
			local side = way
				* (Roads.read(road, road.med, along) + Roads.read(road, road.line, along))
				/ 2
			local x, z = Roads.point(road, along, side)
			local _, _, hx, hz = Roads.at(road, along)
			local at = Vector3.new(x, Roads.surface(road, along, side) + 0.4, z)
			player:RequestStreamAroundAsync(at, 5)
			Do.car(player, kind, CFrame.lookAlong(at, Vector3.new(hx, 0, hz) * way), colour)
			task.wait(0.8)
			return Do.sit(player)
		end
	end
	return "no road " .. id
end
-- On the straight that points most nearly into the sun, driving towards it
function Do.sunward(player, kind, colour)
	local County = require(game:GetService("ReplicatedStorage").Shared.County)
	local Roads = require(game:GetService("ReplicatedStorage").Shared.County.Roads)
	-- The clock is drawn on each player's side only, so the server's own sun stands still
	local light = game:GetService("Lighting")
	light.GeographicLatitude, light.ClockTime = 42.6, workspace:GetAttribute("Clock")
	local sun = light:GetSunDirection()
	local flat = (sun * Vector3.new(1, 0, 1)).Unit
	local best, id, along, way = -1, "", 0, 1
	for _, road in County.load().roads do
		for s = 400, road.len - 900, 100 do
			local _, _, hx, hz = Roads.at(road, s)
			local _, _, kx, kz = Roads.at(road, s + 300)
			local one, two = flat:Dot(Vector3.new(hx, 0, hz)), flat:Dot(Vector3.new(kx, 0, kz))
			local fit = math.min(math.abs(one), math.abs(two))
			if one * two > 0 and fit > best then
				best, id, along, way = fit, road.id, s, math.sign(one)
			end
		end
	end
	Do.put(player, kind, id, along, way, colour)
	return ("%s at %d, %.0f degrees off, sun %.0f up"):format(
		id,
		along,
		math.deg(math.acos(best)),
		math.deg(math.asin(sun.Y))
	)
end
-- Push the car through the ground, to see it come back
function Do.sink(player)
	local root = Vehicles.owned(player).root
	root:SetNetworkOwner(nil)
	root.CFrame -= Vector3.new(0, 25, 0)
	local low = root.Position.Y
	task.wait(3)
	return ("sunk to %.1f, now at %.1f"):format(low, root.Position.Y)
end
-- Move the player's car to their job's next stop and settle it there
function Do.stop(player)
	local s = Work.sessions[player]
	local record = Vehicles.owned(player)
	local goal = s and s.job and s.job.stops[s.job.at]
	if record and goal then
		record.root.Anchored = false
		record.root:SetNetworkOwner(nil)
		record.root.AssemblyLinearVelocity = Vector3.zero
		record.root.CFrame = CFrame.new(goal.x / 0.28, record.root.Position.Y, goal.z / 0.28)
		record.root.Anchored = true
		return goal.name
	end
	return "no job"
end
-- Set the car down where one parks at a place
function Do.at(player, id)
	local County = require(game:GetService("ReplicatedStorage").Shared.County)
	local record = Vehicles.owned(player)
	for _, site in County.load().sites do
		if (site.id == id or site.kind == id) and record then
			local at = Vector3.new(site.stop.x, site.stop.y + 2.6, site.stop.z)
			player:RequestStreamAroundAsync(at, 5)
			record.root.Anchored = false
			record.root:SetNetworkOwner(nil)
			record.root.AssemblyLinearVelocity = Vector3.zero
			record.root.CFrame = CFrame.lookAlong(at, Vector3.new(site.ux, 0, site.uz))
			-- Held until the player's own copy of the ground is there
			record.root.Anchored = true
			task.wait(4)
			record.root.Anchored = false
			record.root:SetNetworkOwner(player)
			return site.name
		end
	end
	return "no place " .. id
end
function Do.money(player, to, jobs)
	local s = Work.sessions[player]
	if to then
		s.profile.money = to
	end
	if jobs then
		s.profile.jobs = jobs
	end
	return ("$%d, %d jobs, saved %s"):format(s.profile.money, s.profile.jobs, tostring(s.saved))
end
-- Show a job as far along as wanted, without driving it
function Do.load(player, kind: string?, at: number?, place: string?)
	local Load = require(script.Parent.Load)
	local stops = {}
	for i = 1, 7 do
		stops[i] = { place = place or "motel" }
	end
	local job =
		{ id = 2, kind = kind, title = "Drive Ruth to the diner", at = at or 2, stops = stops }
	Load.show(player, if kind then job else nil)
	return kind or "nothing"
end
function Do.weather(_, name, hour)
	Weather.hold(name, hour)
end
function Do.traffic(_, most)
	local Traffic = require(script.Parent.Traffic)
	Traffic.most = most or Traffic.most
	return Traffic.report()
end
function Do.set(_, name, value)
	workspace:SetAttribute(name, value)
end

local hook = Instance.new("BindableFunction")
hook.Name = "DevHook"
hook.OnInvoke = function(what: string, ...: any): any
	return Do[what](Players:GetPlayers()[1], ...)
end
hook.Parent = game:GetService("ServerStorage")
return Do
