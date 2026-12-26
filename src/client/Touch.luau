--!strict
--[[
Driving on a phone or tablet: a strip to steer with on the left, two pedals on the right that take more the further up
you press, and a short row for the things that have no switch in the car. Everything else is done by tapping the real
switches (Reach) and dragging to look around (View).
]]
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Board = require(script.Parent.Board)
local Driver = require(script.Parent.Driver)
local Map = require(script.Parent.Map)
local View = require(script.Parent.View)

local Touch = {}
Touch.force = false -- show them without a touch screen, for the tests
local FONT = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.SemiBold)
local INK, PAPER = Color3.fromRGB(240, 236, 226), Color3.fromRGB(16, 18, 17)

local screen: ScreenGui
local strip: Frame
local knob: Frame
local row: Frame
local pedals: { [string]: Frame } = {}
local steering: InputObject? = nil
local pressing: { [string]: InputObject? } = {}
local hidden = false

local function make(class: string, props: { [string]: any }, parent: Instance): any
	local o = Instance.new(class) :: any
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function round(parent: Instance, by: number)
	make("UICorner", { CornerRadius = UDim.new(0, by) }, parent)
end

-- A rubber pedal with its ribs
local function pedal(name: string, ribs: number): Frame
	local f = make("Frame", {
		Name = name,
		Active = true,
		AnchorPoint = Vector2.new(1, 1),
		BackgroundColor3 = PAPER,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
	}, screen)
	round(f, 9)
	make("UIStroke", { Color = INK, Transparency = 0.65, Thickness = 1.5 }, f)
	for i = 1, ribs do
		local rib = make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, i / (ribs + 1)),
			Size = UDim2.new(0.68, 0, 0, 4),
			BackgroundColor3 = INK,
			BackgroundTransparency = 0.55,
			BorderSizePixel = 0,
		}, f)
		round(rib, 2)
	end
	pedals[name] = f
	f.InputBegan:Connect(function(input: InputObject)
		if input.UserInputType == Enum.UserInputType.Touch and not pressing[name] then
			pressing[name] = input
		end
	end)
	return f
end

local function button(text: string, order: number, fn: () -> ())
	local b = make("TextButton", {
		Text = text,
		LayoutOrder = order,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 40),
		BackgroundColor3 = PAPER,
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
		FontFace = FONT,
		TextSize = 18,
		TextColor3 = INK,
	}, row)
	make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, b)
	round(b, 7)
	b.Activated:Connect(fn)
end

local function press(code: Enum.KeyCode): () -> ()
	return function()
		Driver.press(code)
	end
end

function Touch.start()
	screen = make("ScreenGui", {
		Name = "Touch",
		ResetOnSpawn = false,
		Enabled = false,
		DisplayOrder = -1,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
	}, Players.LocalPlayer:WaitForChild("PlayerGui"))
	strip = make("Frame", {
		Active = true,
		AnchorPoint = Vector2.new(0, 1),
		BackgroundColor3 = PAPER,
		BackgroundTransparency = 0.45,
		BorderSizePixel = 0,
	}, screen)
	round(strip, 12)
	make("UIStroke", { Color = INK, Transparency = 0.7, Thickness = 1.5 }, strip)
	make("Frame", { -- straight ahead
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(0, 2, 0.4, 0),
		BackgroundColor3 = INK,
		BackgroundTransparency = 0.6,
		BorderSizePixel = 0,
	}, strip)
	knob = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		BackgroundColor3 = INK,
		BackgroundTransparency = 0.25,
		BorderSizePixel = 0,
	}, strip)
	round(knob, 10)
	strip.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch and not steering then
			steering = input
		end
	end)
	pedal("brake", 4)
	pedal("throttle", 6)
	row = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 8),
		Size = UDim2.new(1, -120, 0, 40),
		BackgroundTransparency = 1,
	}, screen)
	make("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		SortOrder = Enum.SortOrder.LayoutOrder,
		Padding = UDim.new(0, 8),
	}, row)
	button("Engine", 1, press(Enum.KeyCode.I))
	button("Lights", 2, press(Enum.KeyCode.L))
	button("Wipers", 3, press(Enum.KeyCode.J))
	button("Look", 4, function()
		View.inside = not View.inside
	end)
	button("Map", 5, function()
		Map.toggle()
	end)
	button("Work", 6, function()
		Board.toggle()
	end)
	button("Get out", 7, press(Enum.KeyCode.F))
	UserInputService.InputEnded:Connect(function(input)
		if input == steering then
			steering = nil
		end
		for name, held in pressing do
			if held == input then
				pressing[name] = nil
			end
		end
	end)
	-- Dragging anywhere else turns the head
	UserInputService.TouchMoved:Connect(function(input, taken)
		if taken or input == steering or input == pressing.brake or input == pressing.throttle then
			return
		end
		View.turn(Vector2.new(input.Delta.X, input.Delta.Y) * 0.0052)
	end)
end

local function share(name: string): number
	local held = pressing[name]
	if not held then
		return 0
	end
	local f = pedals[name]
	-- The lower edge is a light touch, two thirds up is flat to the floor
	local up = 1 - (held.Position.Y - f.AbsolutePosition.Y) / f.AbsoluteSize.Y
	return math.clamp(0.25 + up * 1.15, 0.25, 1)
end

function Touch.step()
	local finger = Touch.force
		or (
			UserInputService.TouchEnabled
			and UserInputService:GetLastInputType() == Enum.UserInputType.Touch
		)
	local on = finger and Driver.car ~= nil and not View.busy
	if hidden ~= (finger and Driver.ride ~= nil) then
		hidden = not hidden
		GuiService.TouchControlsEnabled = not hidden -- Roblox's own walking stick
	end
	screen.Enabled = on
	local t = Driver.touch
	if not on then
		steering = nil
		table.clear(pressing)
		t.throttle, t.brake, t.steer = 0, 0, 0
		return
	end
	local view = workspace.CurrentCamera.ViewportSize
	local unit = math.clamp(math.min(view.Y * 0.30, view.X * 0.15), 84, 170)
	strip.Position, strip.Size = UDim2.new(0, 26, 1, -26), UDim2.fromOffset(unit * 2.3, unit * 0.62)
	knob.Size = UDim2.fromOffset(unit * 0.4, unit * 0.44)
	pedals.throttle.Position, pedals.throttle.Size =
		UDim2.new(1, -26, 1, -26), UDim2.fromOffset(unit * 0.62, unit * 1.35)
	pedals.brake.Position, pedals.brake.Size =
		UDim2.new(1, -26 - unit * 0.62 - 20, 1, -26), UDim2.fromOffset(unit * 0.86, unit * 0.86)
	local steer = 0
	local held = steering
	if held then
		local across = (held.Position.X - strip.AbsolutePosition.X) / strip.AbsoluteSize.X * 2 - 1
		local past = math.clamp((math.abs(across) - 0.05) / 0.85, 0, 1)
		steer = math.sign(across) * past ^ 1.4
	end
	t.steer = steer
	t.throttle, t.brake = share("throttle"), share("brake")
	knob.Position = UDim2.fromScale(0.5 + 0.41 * math.clamp(steer, -1, 1), 0.5)
	pedals.throttle.BackgroundTransparency = 0.35 - 0.3 * t.throttle
	pedals.brake.BackgroundTransparency = 0.35 - 0.3 * t.brake
end

return Touch
