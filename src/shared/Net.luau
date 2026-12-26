--!strict
-- The messages between players and the server. The server makes them; players wait for them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local NAMES = {
	Telemetry = "UnreliableRemoteEvent", -- driver to server: how the car is being driven
	Cabin = "RemoteEvent", -- a switch was worked
	Car = "RemoteEvent", -- get out, call for my car, set right way up
	Jobs = "RemoteEvent",
	Traffic = "UnreliableRemoteEvent", -- server to players: where the traffic is
	Notice = "RemoteEvent", -- server to player: a line of text
}
local Net = {}
if RunService:IsServer() then
	local folder = Instance.new("Folder")
	folder.Name = "Net"
	for name, class in NAMES do
		local remote = Instance.new(class)
		remote.Name = name
		remote.Parent = folder
		Net[name] = remote
	end
	folder.Parent = ReplicatedStorage
else
	local folder = ReplicatedStorage:WaitForChild("Net")
	for name in NAMES do
		Net[name] = folder:WaitForChild(name)
	end
end
return Net :: {
	Telemetry: UnreliableRemoteEvent,
	Cabin: RemoteEvent,
	Car: RemoteEvent,
	Jobs: RemoteEvent,
	Traffic: UnreliableRemoteEvent,
	Notice: RemoteEvent,
}
