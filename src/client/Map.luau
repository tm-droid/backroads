--!strict
--[[
A folding county road map, as sold at the gas station. G opens it. Drag to move, wheel or pinch to zoom, press a
place to mark the way there. The way is drawn on like a highlighter pen; there is no arrow to follow on the road.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Models = require(Shared.Models)
local Roads = require(Shared.County.Roads)
local Trips = require(Shared.County.Trips)
local Board = require(script.Parent.Board)
local Driver = require(script.Parent.Driver)

local Map = {}
local rgb = Color3.fromRGB
local PAPER, INK, RED, PEN =
	rgb(238, 239, 234), rgb(34, 36, 34), rgb(158, 34, 28), rgb(255, 120, 30)
local SERIF = Font.new("rbxasset://fonts/families/RobotoSlab.json", Enum.FontWeight.Bold)
local PLAIN = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.SemiBold)
local ITALIC = Font.new(
	"rbxasset://fonts/families/Merriweather.json",
	Enum.FontWeight.Regular,
	Enum.FontStyle.Italic
)
local SIZE = 8000 -- studs across

local screen: ScreenGui
local sheet: Frame
local window: Frame
local land: Frame -- everything that moves together
local car: ImageLabel | Frame
local pin: Frame
local pens: Frame
local foot: TextLabel
local zoom, middle = 1.25, Vector2.new(0.5, 0.5)
local names: { any } = {}
local small: { [any]: boolean? } = {} -- shown once there is room
local goal: { id: string, name: string }? = nil
local drawn = ""
local ready = false

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class) :: any
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function place(x: number, z: number): UDim2
	return UDim2.fromScale(x / SIZE + 0.5, z / SIZE + 0.5)
end
local function label(
	text: string,
	x: number,
	z: number,
	props: { [string]: any },
	class: string?
): any
	local all: { [string]: any } = {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = place(x, z),
		AutomaticSize = Enum.AutomaticSize.XY,
		BackgroundTransparency = 1,
		Text = text,
		TextColor3 = INK,
		TextSize = 14,
		FontFace = PLAIN,
		TextStrokeColor3 = rgb(250, 250, 246),
		TextStrokeTransparency = 0.25,
		ZIndex = 5,
	}
	for k, v in props do
		all[k] = v
	end
	local l = make(class or "TextLabel", all, land)
	table.insert(names, l)
	return l
end

local function settle()
	local side = math.max(window.AbsoluteSize.X, window.AbsoluteSize.Y)
	if side == 0 then
		return
	end
	local w = side * zoom
	local half = window.AbsoluteSize / 2 / w
	middle = Vector2.new(
		math.clamp(middle.X, math.min(half.X, 0.5), math.max(1 - half.X, 0.5)),
		math.clamp(middle.Y, math.min(half.Y, 0.5), math.max(1 - half.Y, 0.5))
	)
	land.Size = UDim2.fromOffset(w, w)
	land.Position = UDim2.new(0.5, -middle.X * w, 0.5, -middle.Y * w)
	-- A name that would lie across a more important one is left out until there is room
	local taken: { { Vector2 } } = {}
	for _, l in names do
		local at, turn =
			Vector2.new(l.Position.X.Scale, l.Position.Y.Scale) * w, math.rad(l.Rotation)
		local s = Vector2.new(#l.Text * l.TextSize * 0.5, l.TextSize) -- TextBounds is not known until it has been drawn
		local c, d = math.abs(math.cos(turn)), math.abs(math.sin(turn))
		local reach = Vector2.new(s.X * c + s.Y * d, s.X * d + s.Y * c) / 2
		local free = w > 1500 or not small[l]
		if free then
			for _, t in taken do
				if
					math.abs(t[1].X - at.X) < t[2].X + reach.X
					and math.abs(t[1].Y - at.Y) < t[2].Y + reach.Y
				then
					free = false
					break
				end
			end
		end
		l.Visible = free
		if free then
			table.insert(taken, { at, reach })
		end
	end
end

local function here(): Vector3
	local mine = Driver.ride
	local character = Players.LocalPlayer.Character
	local root = character and character.PrimaryPart
	return if mine then mine.root.Position elseif root then root.Position else Vector3.zero
end

local function nearest(p: Vector3): any
	local best, far = nil, 1e18
	for _, site in County.load().sites do
		local d = (site.stop.x - p.X) ^ 2 + (site.stop.z - p.Z) ^ 2
		if d < far then
			best, far = site, d
		end
	end
	return best
end

local function pen()
	local from = nearest(here())
	local key = (goal and goal.id or "") .. "|" .. from.id
	if key == drawn then
		return
	end
	drawn = key
	pens:ClearAllChildren()
	pin.Visible = goal ~= nil
	if not goal then
		foot.Text = "Press a place to mark the way there"
		return
	end
	for _, site in County.load().sites do
		if site.id == goal.id then
			pin.Position = place(site.stop.x, site.stop.z)
		end
	end
	local line = if from.id == goal.id then nil else Trips.path(County.lanes(), from.id, goal.id)
	if not line then
		foot.Text = goal.name
		return
	end
	-- Start at the car, not at the nearest house
	local me, first, near = here(), 1, 1e18
	for i, p in line do
		local d = (p.X - me.X) ^ 2 + (p.Z - me.Z) ^ 2
		if d < near then
			first, near = i, d
		end
	end
	local far, last = 0, line[first]
	for i = first + 1, #line do
		far += (line[i] - line[i - 1]).Magnitude
		if (line[i] - last).Magnitude > 60 or i == #line then
			local a, b = last, line[i]
			local way = Vector2.new(b.X - a.X, b.Z - a.Z)
			local mid = (a + b) / 2
			make("Frame", {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = place(mid.X, mid.Z),
				Size = UDim2.new((way.Magnitude + 26) / SIZE, 0, 0, 9),
				Rotation = math.deg(math.atan2(way.Y, way.X)),
				BackgroundColor3 = PEN,
				BackgroundTransparency = 0.45,
				BorderSizePixel = 0,
				ZIndex = 3,
			}, pens)
			last = b
		end
	end
	foot.Text = ("%s, %.1f miles by road"):format(goal.name, far * 0.28 / 1609)
end

function Map.open(): boolean
	return sheet ~= nil and sheet.Visible
end

function Map.toggle(open: boolean?)
	if not ready then
		return
	end
	sheet.Visible = if open == nil then not sheet.Visible else open
	if sheet.Visible then
		local p = here()
		middle = Vector2.new(p.X / SIZE + 0.5, p.Z / SIZE + 0.5)
		local job = Board.goal()
		if job then
			local site = nearest(job.spot)
			goal = { id = site.id, name = job.name }
		end
		drawn = ""
		pen()
		settle()
	end
end

function Map.go(id: string?)
	goal = nil
	for _, site in County.load().sites do
		if site.id == id then
			goal = { id = site.id, name = if site.name ~= "" then site.name else site.address }
		end
	end
	pen()
end

local function build()
	screen = make(
		"ScreenGui",
		{ Name = "Map", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 3 },
		Players.LocalPlayer:WaitForChild("PlayerGui")
	)
	sheet = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.94, 0.9),
		BackgroundColor3 = PAPER,
		BorderSizePixel = 0,
		Visible = false,
	}, screen)
	make("UIAspectRatioConstraint", { AspectRatio = 1.28 }, sheet)
	window = make("Frame", {
		Position = UDim2.new(0, 14, 0, 14),
		Size = UDim2.new(1, -28, 1, -64),
		BackgroundColor3 = rgb(206, 224, 182),
		BorderSizePixel = 0,
		ClipsDescendants = true,
		Active = true,
	}, sheet)
	make("UIStroke", { Color = INK, Thickness = 1 }, window)
	land = make("Frame", { BackgroundTransparency = 1 }, window)
	local picture = make(
		"ImageLabel",
		{ Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 1 },
		land
	)
	local content = Models.picture("map_c")
	if content then
		picture.ImageContent = content
	end
	pens = make(
		"Frame",
		{ Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 3 },
		land
	)

	-- Names of roads, laid along them
	local data = County.load()
	for _, road in data.roads do
		for i, part in road.parts do
			local stop = if road.parts[i + 1] then road.parts[i + 1].s else road.len
			local long = stop - part.s
			if part.class ~= "ramp" and long > 260 then
				for k = 1, math.max(1, math.floor(long / 2600)) do
					local s = part.s + long * (k - 0.5) / math.max(1, math.floor(long / 2600))
					local x, z, hx, hz = Roads.at(road, s)
					local turn = math.deg(math.atan2(hz, hx))
					if turn > 90 then
						turn -= 180
					elseif turn < -90 then
						turn += 180
					end
					local name = label(part.name, x, z, { Rotation = turn, TextSize = 13 })
					small[name] = long < 1500 or nil
				end
			end
		end
	end
	-- Districts in italic, businesses as small names that can be pressed
	local areas: { [string]: { x: number, z: number, n: number } } = {}
	for _, site in data.sites do
		local a = areas[site.area] or { x = 0, z = 0, n = 0 }
		a.x += site.stop.x
		a.z += site.stop.z
		a.n += 1
		areas[site.area] = a
		if site.name ~= "" then
			local b = label(site.name, site.stop.x, site.stop.z + 55, {
				TextSize = 13,
				TextColor3 = RED,
				AutoButtonColor = false,
			}, "TextButton")
			b.Activated:Connect(function()
				Map.go(site.id)
			end)
			small[b] = true
		end
	end
	for name, a in areas do
		label(name, a.x / a.n + 260, a.z / a.n, {
			FontFace = ITALIC,
			TextSize = 20,
			TextColor3 = rgb(70, 78, 66),
			TextTransparency = 0.1,
			ZIndex = 4,
		})
	end
	table.sort(names, function(a, b) -- areas, then long roads, then businesses
		return a.TextSize + (if small[a] then 0 else 1) > b.TextSize + (if small[b] then 0 else 1)
	end)

	pin = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(18, 18),
		BackgroundTransparency = 1,
		ZIndex = 7,
		Visible = false,
	}, land)
	-- A cross in red pen
	for _, turn in { 45, -45 } do
		make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(24, 4),
			Rotation = turn,
			BackgroundColor3 = RED,
			BorderSizePixel = 0,
			ZIndex = 7,
		}, pin)
	end
	car = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(12, 22),
		BackgroundColor3 = rgb(28, 60, 130),
		BorderSizePixel = 0,
		ZIndex = 8,
	}, land)
	make("UICorner", { CornerRadius = UDim.new(0, 4) }, car)
	make("UIStroke", { Color = rgb(255, 255, 255), Thickness = 2 }, car)
	make("Frame", { -- the windscreen end
		Position = UDim2.new(0, 2, 0, 5),
		Size = UDim2.new(1, -4, 0, 4),
		BackgroundColor3 = rgb(200, 220, 240),
		BorderSizePixel = 0,
		ZIndex = 9,
	}, car)

	-- Fold lines in the paper
	for i = 1, 3 do
		local crease = make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.fromScale(i / 4, 0),
			Size = UDim2.new(0, 26, 1, 0),
			BackgroundColor3 = if i % 2 == 0 then rgb(255, 255, 255) else rgb(0, 0, 0),
			BorderSizePixel = 0,
			ZIndex = 20,
		}, sheet)
		make("UIGradient", {
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.5, 0.82),
				NumberSequenceKeypoint.new(0.54, 0.97),
				NumberSequenceKeypoint.new(1, 1),
			}),
		}, crease)
	end
	make("TextLabel", {
		Position = UDim2.new(0, 16, 1, -44),
		Size = UDim2.new(0.4, 0, 0, 34),
		BackgroundTransparency = 1,
		Text = "Corbin County, New York",
		FontFace = SERIF,
		TextSize = 24,
		TextColor3 = INK,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, sheet)
	foot = make("TextLabel", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -110, 1, -44),
		Size = UDim2.new(0.45, 0, 0, 34),
		BackgroundTransparency = 1,
		Text = "",
		FontFace = PLAIN,
		TextSize = 18,
		TextColor3 = INK,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextTruncate = Enum.TextTruncate.AtEnd,
	}, sheet)
	local close = make("TextButton", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -14, 1, -44),
		Size = UDim2.fromOffset(84, 34),
		BackgroundColor3 = INK,
		BorderSizePixel = 0,
		Text = "Fold up",
		FontFace = PLAIN,
		TextSize = 17,
		TextColor3 = PAPER,
	}, sheet)
	close.Activated:Connect(function()
		Map.toggle(false)
	end)

	local held: Vector2? = nil
	window.InputBegan:Connect(function(input)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.UserInputType == Enum.UserInputType.Touch
		then
			held = Vector2.new(input.Position.X, input.Position.Y)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.UserInputType == Enum.UserInputType.Touch
		then
			held = nil
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not sheet.Visible then
			return
		end
		local kind = input.UserInputType
		if
			held and (kind == Enum.UserInputType.MouseMovement or kind == Enum.UserInputType.Touch)
		then
			local now = Vector2.new(input.Position.X, input.Position.Y)
			middle -= (now - held) / land.AbsoluteSize.X
			held = now
			settle()
		elseif kind == Enum.UserInputType.MouseWheel then
			zoom = math.clamp(zoom * 1.18 ^ input.Position.Z, 0.8, 5)
			settle()
		end
	end)
	local from = zoom
	window.TouchPinch:Connect(function(_, scale, _, stage)
		if stage == Enum.UserInputState.Begin then
			from = zoom
		end
		held = nil
		zoom = math.clamp(from * scale, 0.8, 5)
		settle()
	end)
	window:GetPropertyChangedSignal("AbsoluteSize"):Connect(settle)
	ready = true
end

local push = Vector2.zero
function Map.start()
	task.delay(4, build)
	UserInputService.InputBegan:Connect(function(input)
		if UserInputService:GetFocusedTextBox() then
			return
		elseif Board.open() then
			return
		elseif
			input.KeyCode == Enum.KeyCode.G
			or input.KeyCode == Enum.KeyCode.DPadUp
			or (input.KeyCode == Enum.KeyCode.ButtonB and Map.open())
		then
			Map.toggle()
		end
	end)
	-- On a gamepad the right stick moves the paper; the shoulder buttons bring it closer or further off
	UserInputService.InputChanged:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Thumbstick2 then
			local p = Vector2.new(input.Position.X, -input.Position.Y)
			push = if p.Magnitude > 0.15 then p else Vector2.zero
		end
	end)
end

local since = 0
function Map.step(dt: number)
	if not ready or not sheet.Visible then
		return
	end
	local closer = (
		if UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, Enum.KeyCode.ButtonR1)
			then 1
			else 0
	)
		- (
			if UserInputService:IsGamepadButtonDown(
					Enum.UserInputType.Gamepad1,
					Enum.KeyCode.ButtonL1
				)
				then 1
				else 0
		)
	if push ~= Vector2.zero or closer ~= 0 then
		middle += push * dt * 0.7 / zoom
		zoom = math.clamp(zoom * 3 ^ (closer * dt), 0.8, 5)
		settle()
	end
	since += dt
	local mine = Driver.ride
	local p = here()
	car.Position = place(p.X, p.Z)
	local look = if mine
		then mine.root.CFrame.LookVector
		else workspace.CurrentCamera.CFrame.LookVector
	car.Rotation = math.deg(math.atan2(look.X, -look.Z))
	if since > 1 then
		since = 0
		pen()
	end
end

-- For tests
function Map.zoom(to: number)
	zoom = to
	settle()
end

return Map
