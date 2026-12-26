--!strict
-- Covers the screen while the county is put together, with true progress, and lifts once your own car stands there.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Visuals = require(script.Parent.Visuals)

local Arrive = {}
local LONGEST = 120 -- seconds, after which it lifts whatever is missing
local SLAB = Font.new("rbxasset://fonts/families/RobotoSlab.json", Enum.FontWeight.Bold)
local SANS = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.Regular)
local screen: ScreenGui
local under: TextLabel
local bar: Frame
local began = os.clock()
local seen: number? = nil
Arrive.done = false

local function label(font: Font, size: number, colour: Color3, y: number): TextLabel
	local l = Instance.new("TextLabel")
	l.FontFace, l.TextSize, l.TextColor3 = font, size, colour
	l.TextXAlignment, l.BackgroundTransparency = Enum.TextXAlignment.Left, 1
	l.AnchorPoint = Vector2.new(0, 1)
	l.Position = UDim2.new(0, 48, 1, y)
	l.Size = UDim2.new(1, -96, 0, size + 8)
	return l
end

function Arrive.start()
	screen = Instance.new("ScreenGui")
	screen.Name, screen.ResetOnSpawn, screen.IgnoreGuiInset = "Arrive", false, true
	screen.DisplayOrder = 100
	local cover = Instance.new("Frame")
	cover.Name, cover.Size, cover.BorderSizePixel = "Cover", UDim2.fromScale(1, 1), 0
	cover.BackgroundColor3 = Color3.fromRGB(17, 18, 18)
	cover.Active = true
	cover.Parent = screen
	local title = label(SLAB, 54, Color3.fromRGB(226, 226, 220), -96)
	title.Text = "Backroads"
	title.Parent = cover
	under = label(SANS, 20, Color3.fromRGB(150, 150, 144), -66)
	under.Text = "Corbin County, New York"
	under.Parent = cover
	-- The dashed centre line of a road, painted as far as things have got
	bar = Instance.new("Frame")
	bar.AnchorPoint, bar.Position = Vector2.new(0, 1), UDim2.new(0, 48, 1, -44)
	bar.Size, bar.BackgroundTransparency, bar.ClipsDescendants = UDim2.new(0, 0, 0, 4), 1, true
	bar.Parent = cover
	for i = 0, 9 do
		local dash = Instance.new("Frame")
		dash.Size, dash.Position = UDim2.fromOffset(24, 4), UDim2.fromOffset(i * 40, 0)
		dash.BackgroundColor3, dash.BorderSizePixel = Color3.fromRGB(214, 158, 28), 0
		dash.Parent = bar
	end
	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

local function mine(): boolean
	for _, car in Visuals.cars do
		if car.model:GetAttribute("Owner") == Players.LocalPlayer.UserId then
			return car.ready and Visuals.fetched[car.kind] ~= nil
		end
	end
	return false
end

function Arrive.step()
	if Arrive.done then
		return
	end
	local shelf = ReplicatedStorage:FindFirstChild("Models")
	local part = 0
	if shelf then
		local total = shelf:GetAttribute("Total") or 0
		part = if shelf:GetAttribute("Ready")
			then 0.9
			elseif total > 0 then 0.9 * #shelf:GetChildren() / total
			else 0
	end
	under.Text = if part < 0.9 then "Corbin County, New York" else "Bringing your car round"
	bar.Size = UDim2.fromOffset(384 * part, 4)
	-- A moment longer, for the car's own surfaces
	seen = if mine() then seen or os.clock() else nil
	if seen and os.clock() - seen > 1.5 or os.clock() - began > LONGEST then
		Arrive.done = true
		bar.Size = UDim2.fromOffset(384, 4)
		local cover = screen:FindFirstChild("Cover") :: Frame
		local how = TweenInfo.new(1.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		TweenService:Create(cover, how, { BackgroundTransparency = 1 }):Play()
		for _, d in cover:GetDescendants() do
			if d:IsA("TextLabel") then
				TweenService:Create(d, how, { TextTransparency = 1 }):Play()
			elseif d:IsA("Frame") and d ~= bar then
				TweenService:Create(d, how, { BackgroundTransparency = 1 }):Play()
			end
		end
		task.delay(1.5, function()
			screen:Destroy()
		end)
	end
end

return Arrive
