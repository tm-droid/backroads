--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Models = require(ReplicatedStorage:WaitForChild("Shared").Models)
local Reach = require(script.Reach)
local Sky = require(ReplicatedStorage.Shared.Sky)
local Arrive = require(script.Arrive)
local Birds = require(script.Birds)
local Board = require(script.Board)
local Deer = require(script.Deer)
local Distance = require(script.Distance)
local Driver = require(script.Driver)
local Drops = require(script.Drops)
local Fall = require(script.Fall)
local Focus = require(script.Focus)
local Glare = require(script.Glare)
local Glass = require(script.Glass)
local Guide = require(script.Guide)
local Hud = require(script.Hud)
local Lamps = require(script.Lamps)
local Map = require(script.Map)
local Marks = require(script.Marks)
local Mirrors = require(script.Mirrors)
local Pace = require(script.Pace)
local Parking = require(script.Parking)
local People = require(script.People)
local Plants = require(script.Plants)
local Puddles = require(script.Puddles)
local Riders = require(script.Riders)
local Sound = require(script.Sound)
local Touch = require(script.Touch)
local Tow = require(script.Tow)
local Traffic = require(script.Traffic)
local View = require(script.View)
local Visuals = require(script.Visuals)
local Wind = require(script.Wind)

-- Road surfaces get their texture on each player's side
local function road(o: Instance)
	if o:IsA("BasePart") and o:GetAttribute("Skin") then
		task.spawn(Models.dress, o)
	end
end
workspace.DescendantAdded:Connect(road)
for _, o in workspace:GetChildren() do
	if string.sub(o.Name, 1, 4) == "Road" then
		for _, p in o:GetChildren() do
			road(p)
		end
	end
end
Arrive.start()
Visuals.start()
task.spawn(Visuals.fetch)
Driver.start()
View.start()
Hud.start()
Fall.start()
task.spawn(Drops.start)
task.spawn(Distance.start)
Glare.start()
Sound.start()
Traffic.start()
Lamps.start()
task.spawn(Plants.start)
task.spawn(Marks.start)
task.spawn(Birds.start)
task.spawn(Puddles.start)
task.delay(3, Mirrors.start)
Board.start()
Map.start()
Reach.start()
Touch.start()
Guide.start()
Pace.start()
local since = 1
RunService.RenderStepped:Connect(function(dt)
	Hud.step(dt)
	Board.step()
	Map.step(dt)
	Fall.step(dt)
	Drops.step(dt)
	Distance.step()
	Glare.step(dt)
	Focus.step(dt)
	Glass.step(dt)
	Wind.step(dt)
	Plants.step(dt)
	Parking.step(dt)
	Tow.step(dt)
	People.step(dt)
	Riders.step(dt)
	Traffic.step(dt)
	Lamps.step(dt)
	Marks.step(dt)
	Birds.step(dt)
	Deer.step(dt)
	Puddles.step(dt)
	Reach.step()
	Touch.step()
	Arrive.step()
	Guide.step(dt)
	Mirrors.step()
	Sound.step(dt)
	Pace.step(dt)
	Hud.busy = Board.open() or Map.open()
	View.busy = Hud.busy
	Driver.busy, Driver.choosing = Hud.busy, Board.open()
	since += dt
	if since > 0.25 then
		since = 0
		local function read(name: string): number
			return workspace:GetAttribute(name) or 0
		end
		Sky.apply(workspace:GetAttribute("Clock") or 16.4, {
			cloud = read("Cloud"),
			rain = read("Rain"),
			snow = read("Snowing"),
			fog = read("Fog"),
		})
	end
end)

if RunService:IsStudio() then
	require(script.Dev)
end
