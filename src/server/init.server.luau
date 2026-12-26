--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Rig = require(ReplicatedStorage.Shared.Drive.Rig)
require(ReplicatedStorage.Shared.Net)
local County = require(ReplicatedStorage.Shared.County)
local Growth = require(script.Growth)
local Models = require(ReplicatedStorage.Shared.Models)
local Parking = require(script.Parking)
local Town = require(script.Town)
local Traffic = require(script.Traffic)
local Vehicles = require(script.Vehicles)
local Weather = require(script.Weather)
local Work = require(script.Work)

workspace.Gravity = Rig.GRAVITY
Weather.start()
task.spawn(Growth.start)
Traffic.passed = Work.ticket
task.spawn(Traffic.start)

task.spawn(function()
	local began = os.clock()
	Models.prepare()
	print(("models ready in %.1f s"):format(os.clock() - began))
	-- The road surfaces. Wheels run on the plain slabs in County.Floor under them
	for _, quarter in { "NW", "NE", "SW", "SE" } do
		local road = Models.get("County" .. quarter)
		if road then
			local copy = road:Clone()
			for _, part in copy:GetChildren() do
				if Models.weathers(part) then
					part:AddTag("Road")
				end
			end
			copy.Name = "Road" .. quarter
			copy.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
			copy.Parent = workspace
		end
	end
	print(Town.build())
	print(Parking.build())
	local crops = Models.get("Crops")
	if crops then
		local copy = crops:Clone()
		for _, part in copy:GetChildren() do
			if part:IsA("BasePart") then
				part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow =
					false, false, false, part.Name:sub(1, 4) == "Corn"
			end
		end
		copy.Name = "Fields"
		copy.Parent = workspace
	end
end)

-- New arrivals wake up at the motel, each with a car in its own bay.
local motel
for _, site in County.load().sites do
	if site.id == "motel" then
		motel = site
	end
end
local function bay(i: number): CFrame
	local s = motel.spots[(i - 1) % #motel.spots + 1]
	local at = Vector3.new(s.x, s.y + 0.4, s.z)
	return CFrame.lookAlong(at, Vector3.new(s.hx, 0, s.hz))
end
-- The first bay with no car in it or near it
local function free(): CFrame
	for i = 1, #motel.spots do
		local at, clear = bay(i), true
		for _, record in Vehicles.records do
			if (record.root.Position - at.Position).Magnitude < 10 then
				clear = false
			end
		end
		if clear then
			return at
		end
	end
	return bay(1)
end
local START = bay(1)
local pad = Instance.new("SpawnLocation")
pad.Size, pad.CFrame, pad.Anchored = Vector3.new(6, 1, 6), START * CFrame.new(-9, 0, 0), true
pad.Transparency, pad.CanCollide, pad.Duration = 1, true, 0
pad.Parent = workspace

local function join(player: Player)
	if not Work.join(player) then
		return
	end
	local function arrive(character: Model)
		local human = character:WaitForChild("Humanoid") :: Humanoid
		human.UseJumpPower, human.JumpHeight, human.WalkSpeed = false, 1.8, 9
		-- Waking up here with the car miles away would leave you on foot
		local record = Vehicles.owned(player)
		if not record then
			Work.car(player, free())
		elseif
			not Vehicles.driver(record)
			and (record.root.Position - START.Position).Magnitude > 150
		then
			Work.bring(player, free())
		end
	end
	player.CharacterAdded:Connect(arrive)
	if player.Character then
		arrive(player.Character)
	end
end
Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end

if game:GetService("RunService"):IsStudio() then
	require(script.Dev)
end
