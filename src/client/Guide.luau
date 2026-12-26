--!strict
--[[
The first few minutes: one line at a time saying what to do next, until the first job is paid. It looks at how things
stand instead of keeping count, so it is never out of step, and it never comes back once a job has been done.
]]
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Arrive = require(script.Parent.Arrive)
local Board = require(script.Parent.Board)
local Driver = require(script.Parent.Driver)
local Glass = require(script.Parent.Glass)
local Map = require(script.Parent.Map)
local View = require(script.Parent.View)

local Guide = {}
local label: TextLabel
local since, mapped, away = 0, false, 0
local LONG, IDLE = 12, 30 -- seconds a hint stays while driving, and standing still until it comes back
local age, idle = 0, 0

local function words(): string
	local known, jobs, job = Board.known()
	if not Arrive.done or not known or jobs > 0 or View.busy then
		return ""
	end
	local finger = UserInputService:GetLastInputType() == Enum.UserInputType.Touch
	local pad = UserInputService:GetLastInputType().Name:find("Gamepad") ~= nil
	local function key(k: string, p: string, touch: string): string
		return if finger then touch elseif pad then "press " .. p else "press " .. k
	end
	local car = Driver.car
	if not car then
		return if Driver.ride
			then ""
			else "That's your car. Walk up to the driver's door and get in."
	elseif car.model:GetAttribute("Flat") == true and not car.feed.running then
		return ("The battery is dead. To fit a new one, %s and look under Garage."):format(
			key("B", "Select", "tap Work")
		)
	elseif not car.feed.running then
		return ("To start the engine, %s, or click the key."):format(key("I", "Y", "tap Engine"))
	elseif not job then
		return ("Now for some money: %s and take a job."):format(key("B", "Select", "tap Work"))
	elseif not mapped then
		return ("The way there is on the road map: %s."):format(
			key("G", "up on the D-pad", "tap Map")
		)
	elseif Glass.level > 0.55 then
		return "The glass is misting up. Look at the blower and click it, or open a window."
	elseif car.feed.speed < 2 and away < 1 then
		return if finger
			then "Right pedal to go, left pedal to stop. Slide the strip to steer."
			elseif pad then "Right trigger to go, left trigger to stop."
			else "W to go, S to stop, A and D to steer."
	end
	return ""
end

function Guide.start()
	local screen = Instance.new("ScreenGui")
	screen.Name, screen.ResetOnSpawn, screen.IgnoreGuiInset = "Guide", false, true
	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	label = Instance.new("TextLabel")
	label.AnchorPoint, label.Position = Vector2.new(0.5, 0), UDim2.new(0.5, 0, 0, 128)
	label.Size, label.BackgroundTransparency = UDim2.new(0.8, 0, 0, 30), 1
	label.FontFace =
		Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.SemiBold)
	label.TextSize, label.TextColor3, label.TextStrokeTransparency =
		24, Color3.fromRGB(240, 236, 226), 0.45
	label.TextWrapped, label.Text = true, ""
	label.Parent = screen
end

function Guide.step(dt: number)
	mapped = mapped or Map.open()
	local car = Driver.car
	if car and car.feed.speed > 3 then
		away += dt
	end
	since += dt
	-- Someone out for a drive has read it: it fades, and comes back when they have stood still for a while
	local rolling = car ~= nil and car.feed.running and car.feed.speed > 2
	idle = if rolling then 0 else idle + dt
	age = if rolling then age + dt elseif idle > IDLE then 0 else age
	if since > 0.25 then
		since = 0
		local new = words()
		if new ~= label.Text then
			label.Text, age = new, 0
		end
	end
	local gone = math.clamp((age - LONG) / 1.5, 0, 1)
	label.TextTransparency, label.TextStrokeTransparency = gone, 0.45 + 0.55 * gone
end

return Guide
