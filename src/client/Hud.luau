--!strict
-- As little as possible on screen: the car's own dials do the work. Key help, a gear letter, notices.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Net = require(ReplicatedStorage:WaitForChild("Shared").Net)
local Driver = require(script.Parent.Driver)
local View = require(script.Parent.View)

local Hud = {}
Hud.busy = false -- something else has the screen
local FONT = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.SemiBold)
local INK, PAPER = Color3.fromRGB(240, 236, 226), Color3.fromRGB(16, 18, 17)

local function make(class: string, props: { [string]: any }, parent: Instance): any
	local o = Instance.new(class) :: any
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function label(props: { [string]: any }, parent: Instance): TextLabel
	local all = {
		BackgroundTransparency = 1,
		FontFace = FONT,
		TextColor3 = INK,
		TextSize = 18,
		TextStrokeTransparency = 0.75,
		TextXAlignment = Enum.TextXAlignment.Left,
	}
	for k, v in props do
		all[k] = v
	end
	return make("TextLabel", all, parent)
end

local HELP = {
	{ "I", "Start or stop the engine" },
	{ "W  S  A  D", "Drive, brake and steer" },
	{ "Space", "Handbrake" },
	{ "Click", "Use the switch you look at" },
	{ "V", "Look from inside or outside" },
	{ "Z  X  C", "Left, hazards, right" },
	{ "L  K", "Lights, high beam" },
	{ "J", "Wipers" },
	{ "R", "Radio" },
	{ "H", "Horn" },
	{ "M", "Manual gears (Q, E, Shift for clutch)" },
	{ "N", "Driving help on or off" },
	{ "F", "Get out" },
	{ "Y", "Four-wheel drive (pickup)" },
	{ "G", "Road map" },
	{ "B", "Work, garage and cars" },
	{ "Tab", "Hide this list" },
}
local PAD = {
	{ "Y", "Start or stop the engine" },
	{ "Triggers", "Drive and brake" },
	{ "Left stick", "Steer; press it for the horn" },
	{ "Right stick", "Look; press it to use a switch" },
	{ "A", "Handbrake" },
	{ "X", "Look from inside or outside" },
	{ "B", "Get out, once you have stopped" },
	{ "Left, right", "Indicators" },
	{ "Down", "Wipers" },
	{ "Up", "Road map" },
	{ "Select", "Work, garage and cars" },
}

local screen: ScreenGui
local gear: TextLabel
local speed: TextLabel
local mode: TextLabel
local note: TextLabel
local helps: { keys: Frame, pad: Frame }
local wanted = true
local shown = 0 -- seconds the key list has been up

function Hud.notice(text: string, seconds: number?)
	note.Text = text
	note.TextTransparency, note.TextStrokeTransparency = 0, 0.75
	local stamp = (note:GetAttribute("Stamp") or 0) + 1
	note:SetAttribute("Stamp", stamp)
	task.delay(seconds or 5, function()
		if note:GetAttribute("Stamp") == stamp then
			TweenService
				:Create(
					note,
					TweenInfo.new(0.6),
					{ TextTransparency = 1, TextStrokeTransparency = 1 }
				)
				:Play()
		end
	end)
end

-- A list of what the keys or buttons do. wide: room for their names
local function list(rows: { { string } }, wide: number): Frame
	local frame = make("Frame", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 20, 1, -20),
		Size = UDim2.fromOffset(wide + 244, #rows * 23 + 16),
		BackgroundColor3 = PAPER,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
		Visible = false,
	}, screen)
	for i, row in rows do
		label({
			Position = UDim2.fromOffset(12, 8 + (i - 1) * 23),
			Size = UDim2.fromOffset(wide, 23),
			Text = row[1],
			TextColor3 = Color3.fromRGB(236, 190, 92),
			TextStrokeTransparency = 1,
		}, frame)
		label({
			Position = UDim2.fromOffset(wide + 14, 8 + (i - 1) * 23),
			Size = UDim2.fromOffset(224, 23),
			Text = row[2],
			TextStrokeTransparency = 1,
		}, frame)
	end
	return frame
end

function Hud.start()
	screen = make(
		"ScreenGui",
		{ Name = "Hud", ResetOnSpawn = false, IgnoreGuiInset = true },
		Players.LocalPlayer:WaitForChild("PlayerGui")
	)
	note = label({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.13),
		Size = UDim2.fromOffset(620, 60),
		TextSize = 24,
		TextWrapped = true,
		Text = "",
		TextTransparency = 1,
		TextStrokeTransparency = 1,
		TextXAlignment = Enum.TextXAlignment.Center,
	}, screen)
	speed = label({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -64, 1, -22),
		Size = UDim2.fromOffset(130, 40),
		TextSize = 34,
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Right,
	}, screen)
	gear = label({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -24, 1, -22),
		Size = UDim2.fromOffset(32, 40),
		TextSize = 34,
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Right,
	}, screen)
	mode = label({
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -24, 1, -60),
		Size = UDim2.fromOffset(260, 20),
		TextSize = 16,
		Text = "",
		TextXAlignment = Enum.TextXAlignment.Right,
	}, screen)
	helps = { keys = list(HELP, 86), pad = list(PAD, 128) }
	UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Tab then
			wanted, shown = not wanted, 0
		end
	end)
	Net.Notice.OnClientEvent:Connect(function(text, seconds)
		if type(text) == "string" then
			Hud.notice(text, seconds)
		end
	end)
end

function Hud.step(dt: number)
	local car = Driver.car
	if (helps.keys.Visible or helps.pad.Visible) and car and car.feed.speed > 2 then
		shown += dt -- it bows out by itself once you are under way
		wanted = wanted and shown < 12
	end
	local last = UserInputService:GetLastInputType()
	local pad = string.find(last.Name, "Gamepad") ~= nil
	local up = car ~= nil and wanted and not Hud.busy
	helps.pad.Visible = up and pad
	helps.keys.Visible = up
		and not pad
		and last ~= Enum.UserInputType.Touch
		and UserInputService.KeyboardEnabled
	local outside = car ~= nil and not View.inside
	speed.Text = if outside and car then ("%d mph"):format(math.abs(car.feed.speed) * 2.237) else ""
	if car then
		local g = car.feed.gear
		gear.Text = if g == -1
			then "R"
			elseif g == 0 then "N"
			elseif Driver.manual then tostring(g)
			else "D"
		mode.Text = (if Driver.manual then "Manual" else "Automatic")
			.. (if Driver.relaxed then ", driving help on" else ", driving help off")
	else
		gear.Text, mode.Text = "", ""
	end
end

return Hud
