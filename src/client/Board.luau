--!strict
--[[
Work, money and the garage. A paper notice on the wall of the feed store, not an app: off-white card, black type, one red.
B opens it. While a job runs, one line at the top says where next and a post marks the stop.
]]
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Net = require(Shared.Net)
local Profile = require(Shared.Jobs.Profile)
local Specs = require(Shared.Drive.Specs)
local Wear = require(Shared.Jobs.Wear)
local Driver = require(script.Parent.Driver)

local Board = {}
local CARD, INK, SOFT, RED =
	Color3.fromRGB(226, 226, 220),
	Color3.fromRGB(28, 28, 26),
	Color3.fromRGB(104, 102, 96),
	Color3.fromRGB(158, 34, 28)
local TITLE = Font.new("rbxasset://fonts/families/RobotoSlab.json", Enum.FontWeight.Bold)
local BODY = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.Regular)
local STRONG = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.SemiBold)
local ACT = { load = "Load up", drop = "Hand over", pick = "Pick up", set = "Let out" }

type State = { [string]: any }
local state: State = {}
local offers: { any } = {}
local page = "work"
local screen: ScreenGui
local card: Frame
local list: ScrollingFrame
local heading: TextLabel
local purse: TextLabel
local line: TextLabel
local act: TextButton
local post: Part
local tabs: { [string]: TextButton } = {}

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class) :: any
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function text(class: string, props: { [string]: any }, parent: Instance): any
	local all = {
		BackgroundTransparency = 1,
		FontFace = BODY,
		TextColor3 = INK,
		TextSize = 18,
		TextXAlignment = Enum.TextXAlignment.Left,
		BorderSizePixel = 0,
	}
	for k, v in props do
		(all :: any)[k] = v
	end
	return make(class, all, parent)
end

local function ask(what: string, value: any?)
	Net.Jobs:FireServer(what, value)
end

-- One entry on the card: a name, a line under it, and something to press on the right
local function row(
	order: number,
	name: string,
	under: string,
	button: string?,
	dim: boolean?,
	press: (() -> ())?
)
	local r = make(
		"Frame",
		{ Size = UDim2.new(1, -10, 0, 58), BackgroundTransparency = 1, LayoutOrder = order },
		list
	)
	text("TextLabel", {
		Size = UDim2.new(1, -130, 0, 24),
		Position = UDim2.fromOffset(0, 6),
		Text = name,
		FontFace = STRONG,
		TextSize = 19,
		TextTruncate = Enum.TextTruncate.AtEnd,
	}, r)
	text("TextLabel", {
		Size = UDim2.new(1, -130, 0, 20),
		Position = UDim2.fromOffset(0, 30),
		Text = under,
		TextColor3 = SOFT,
		TextSize = 16,
		TextTruncate = Enum.TextTruncate.AtEnd,
	}, r)
	make("Frame", {
		Size = UDim2.new(1, 0, 0, 1),
		Position = UDim2.new(0, 0, 1, -1),
		BackgroundColor3 = INK,
		BackgroundTransparency = 0.8,
		BorderSizePixel = 0,
	}, r)
	if button then
		local b = text("TextButton", {
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.fromScale(1, 0.48),
			Size = UDim2.fromOffset(118, 38),
			BackgroundTransparency = if dim then 1 else 0,
			BackgroundColor3 = INK,
			TextColor3 = if dim then SOFT else CARD,
			Text = button,
			FontFace = STRONG,
			TextXAlignment = Enum.TextXAlignment.Center,
			AutoButtonColor = not dim,
		}, r)
		if press and not dim then
			b.Activated:Connect(press)
		end
	end
end

local function words(left: number): string
	return if left > 0.85
		then "As new"
		elseif left > 0.6 then "Good"
		elseif left > 0.35 then "Worn"
		elseif left > 0.08 then "Poor"
		else "Finished"
end

-- Horsepower, from the same torque curve the physics uses
local function power(kind: string): number
	local best = 0
	for _, point in Specs[kind].torque do
		best = math.max(best, point[1] * point[2] / 7127)
	end
	return math.round(best)
end

local function draw()
	if not card.Visible then
		return
	end
	for _, c in list:GetChildren() do
		if c:IsA("Frame") then
			c:Destroy()
		end
	end
	for name, tab in tabs do
		tab.TextColor3 = if name == page then INK else SOFT
		local under = tab:FindFirstChild("Under") :: Frame
		under.Visible = name == page
	end
	purse.Text = "$" .. tostring(state.money or 0)
	if page == "work" then
		heading.Text = "Work going"
		if state.job then
			row(1, state.job.title, state.job.note, "Drop it", false, function()
				ask("quit")
			end)
		else
			for i, o in offers do
				local when = ("%d stops, about %d min"):format(
					o.stops,
					math.max(1, math.round(o.minutes))
				)
				row(
					i,
					o.title,
					when .. (if o.hurry then ", in a hurry" else ""),
					"$" .. o.pay .. "  Take",
					false,
					function()
						ask("take", o.id)
						card.Visible = false
					end
				)
			end
		end
	elseif page == "garage" then
		heading.Text = "Your car"
		for i, part in state.shop or {} do
			local under = if part.left
				then words(part.left) .. (if part.fault then ". " .. part.fault else "")
				else ""
			if part.id == "inspection" then
				under = if part.price > 0 then "Needed once the car is sound" else "Passed"
			elseif part.id == "winter" then
				under = if part.price > 0
					then "Half as much grip again on snow and ice"
					else "Fitted"
			elseif part.id == "body" and part.price > 0 then
				under ..= ". Counts when you sell"
			end
			local done = (part.price or 0) <= 0
			row(i, part.name, under, if done then "Fine" else "$" .. part.price, done, function()
				ask("fix", part.id)
			end)
		end
	else
		heading.Text = "Your cars"
		for i, car in state.cars or {} do
			local here = i == state.using
			row(
				i,
				car.kind,
				(string.gsub(("%d miles"):format(car.km * 0.6214 // 1), "(%d)(%d%d%d) ", "%1,%2 ")),
				if here then "In use" else "Bring out",
				here,
				function()
					ask("use", i)
				end
			)
		end
		local owned = #(state.cars or {})
		if state.job then
			row(20, "Finish the job first", "Then you can buy and sell", nil)
			return
		end
		local shelf = ReplicatedStorage:FindFirstChild("Models")
		for kind, sale in Profile.DEALER do
			if not (shelf and shelf:FindFirstChild(kind)) then
				continue
			end
			local ready = (state.level or 1) >= sale.level
			row(
				30 + sale.price // 100,
				"For sale: " .. kind:lower(),
				if ready
					then ("%d hp, 30,000 miles, one owner"):format(power(kind))
					else ("Not until you are level %d"):format(sale.level),
				"$" .. sale.price,
				not ready or (state.money or 0) < sale.price,
				function()
					ask("buy", kind)
				end
			)
		end
		for i, car in state.cars or {} do
			if owned > 1 and i ~= state.using then
				local worth = Wear.value(car.wear, Profile.DEALER[car.kind].price)
				row(
					500 + i,
					"Sell the " .. car.kind:lower(),
					"As it stands",
					"$" .. worth,
					false,
					function()
						ask("sell", i)
					end
				)
			end
		end
	end
end

-- With a gamepad something must be picked out for the stick to move from, and again after each redraw
local function choose()
	if string.find(UserInputService:GetLastInputType().Name, "Gamepad") == nil then
		return
	end
	local at = GuiService.SelectedObject
	if at and at:IsDescendantOf(card) then
		return
	end
	local first: GuiObject? = nil
	for _, b in list:GetDescendants() do
		if b:IsA("TextButton") and b.BackgroundTransparency < 1 then
			if not first or b.AbsolutePosition.Y < first.AbsolutePosition.Y then
				first = b
			end
		end
	end
	GuiService.SelectedObject = first or tabs[page]
end
function Board.toggle(open: boolean?)
	card.Visible = if open == nil then not card.Visible else open
	if card.Visible then
		ask("board")
		draw()
	elseif GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(card) then
		GuiService.SelectedObject = nil
	end
end

function Board.open(): boolean
	return card.Visible
end

-- Where the job wants us next
function Board.goal(): { spot: Vector3, name: string }?
	local job = state.job
	return if job and job.spot then { spot = job.spot, name = job.name } else nil
end

local doing = "here" -- what the button under the top line does now
function Board.here()
	if act.Visible then
		ask(doing)
	end
end

-- For the guide: how far along a new player is
function Board.known(): (boolean, number, any)
	return state.money ~= nil, state.jobs or 0, state.job
end
function Board.turn(to: string)
	page = to
end

function Board.start()
	screen = make(
		"ScreenGui",
		{ Name = "Board", ResetOnSpawn = false, IgnoreGuiInset = true },
		Players.LocalPlayer:WaitForChild("PlayerGui")
	)
	card = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.92, 0.8),
		BackgroundColor3 = CARD,
		BorderSizePixel = 0,
		Visible = false,
	}, screen)
	make("UISizeConstraint", { MaxSize = Vector2.new(560, 620) }, card)
	make("UIPadding", {
		PaddingLeft = UDim.new(0, 28),
		PaddingRight = UDim.new(0, 28),
		PaddingTop = UDim.new(0, 22),
		PaddingBottom = UDim.new(0, 18),
	}, card)
	heading = text(
		"TextLabel",
		{ Size = UDim2.new(1, -120, 0, 36), FontFace = TITLE, TextSize = 30, Text = "" },
		card
	)
	purse = text("TextLabel", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.fromOffset(120, 36),
		FontFace = TITLE,
		TextSize = 26,
		TextColor3 = RED,
		TextXAlignment = Enum.TextXAlignment.Right,
		Text = "",
	}, card)
	for i, tab in { { "work", "Work" }, { "garage", "Garage" }, { "cars", "Cars" } } do
		local b = text("TextButton", {
			Position = UDim2.fromOffset((i - 1) * 92, 46),
			Size = UDim2.fromOffset(80, 30),
			Text = tab[2],
			FontFace = STRONG,
		}, card)
		make("Frame", {
			Name = "Under",
			Size = UDim2.fromOffset(52, 2),
			Position = UDim2.fromScale(0, 1),
			BackgroundColor3 = RED,
			BorderSizePixel = 0,
		}, b)
		b.Activated:Connect(function()
			page = tab[1]
			draw()
		end)
		tabs[tab[1]] = b
	end
	list = make("ScrollingFrame", {
		Position = UDim2.fromOffset(0, 90),
		Size = UDim2.new(1, 0, 1, -122),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 4,
		ScrollBarImageColor3 = INK,
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		CanvasSize = UDim2.new(),
	}, card)
	make("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder }, list)
	local close = text("TextButton", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.fromOffset(120, 26),
		Text = "Close  (B)",
		TextColor3 = SOFT,
		TextSize = 16,
	}, card)
	close.Activated:Connect(function()
		Board.toggle(false)
	end)
	line = text("TextLabel", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 44),
		Size = UDim2.new(0.8, 0, 0, 26),
		TextColor3 = Color3.fromRGB(240, 238, 230),
		TextStrokeTransparency = 0.6,
		FontFace = STRONG,
		TextSize = 21,
		TextXAlignment = Enum.TextXAlignment.Center,
		Text = "",
	}, screen)
	act = text("TextButton", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 78),
		Size = UDim2.fromOffset(230, 40),
		BackgroundTransparency = 0,
		BackgroundColor3 = CARD,
		TextXAlignment = Enum.TextXAlignment.Center,
		FontFace = STRONG,
		Visible = false,
		Text = "",
	}, screen)
	act.Activated:Connect(Board.here)
	-- A surveyor's stake with a flag at the stop, not a column of light
	post = make("Part", {
		Name = "Stop",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Size = Vector3.new(0.18, 5, 0.18),
		Material = Enum.Material.Wood,
		Color = Color3.fromRGB(176, 142, 96),
	})
	local flag = make("Part", {
		Name = "Flag",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Size = Vector3.new(0.05, 1, 1.5),
		Material = Enum.Material.Fabric,
		Color = Color3.fromRGB(230, 88, 24),
	}, post)
	Net.Jobs.OnClientEvent:Connect(function(what, value)
		if what == "state" then
			if not state.money and type(value.relaxed) == "boolean" then
				Driver.relaxed = value.relaxed -- as they left it last time
			end
			state = value
			local job = state.job
			post.Parent = if job and job.spot then workspace else nil
			if job and job.spot then
				post.CFrame = CFrame.new(job.spot + Vector3.new(0, 2.5, 0))
				flag.CFrame = post.CFrame * CFrame.new(0, 1.9, 0.8)
			end
		elseif what == "offers" then
			offers = value
		end
		draw()
	end)
	UserInputService.InputBegan:Connect(function(input)
		if UserInputService:GetFocusedTextBox() then
			return
		elseif input.KeyCode == Enum.KeyCode.B or input.KeyCode == Enum.KeyCode.ButtonSelect then
			Board.toggle()
		elseif card.Visible and input.UserInputType == Enum.UserInputType.Gamepad1 then
			-- B closes it, the shoulder buttons turn to the next or last page; the rest is Roblox's own
			local order = { "work", "garage", "cars" }
			local by = if input.KeyCode == Enum.KeyCode.ButtonR1
				then 1
				elseif input.KeyCode == Enum.KeyCode.ButtonL1 then -1
				else 0
			if input.KeyCode == Enum.KeyCode.ButtonB then
				Board.toggle(false)
			elseif by ~= 0 then
				page = order[((table.find(order, page) or 1) - 1 + by) % 3 + 1]
				GuiService.SelectedObject = nil
				draw()
			end
		elseif
			input.KeyCode == Enum.KeyCode.T
			or (input.KeyCode == Enum.KeyCode.ButtonA and act.Visible)
		then
			Board.here()
		end
	end)
end

local stations: { Vector3 }? = nil
local function pumps(): { Vector3 }
	if not stations then
		local found = {}
		for _, site in County.load().sites do
			if site.serves == "fuel" then
				table.insert(found, Vector3.new(site.stop.x, site.stop.y, site.stop.z))
			end
		end
		stations = found
	end
	return stations :: { Vector3 }
end

local struggling: number? = nil -- since when the car has been stuck
local helpUntil = 0
function Board.step()
	if card.Visible then
		choose()
	end
	local job, car = state.job, Driver.car
	local key = if UserInputService.KeyboardEnabled then "  (T)" else ""
	-- The pumps, or a can when the tank is dry
	local offer: string? = nil
	if car and math.abs(car.feed.speed) < 0.6 then
		local tank = Specs[car.kind].tank
		if car.feed.fuel < tank * 0.94 then
			for _, spot in pumps() do
				if (spot - car.root.Position).Magnitude * 0.28 < 20 then
					offer, doing = "Fill up", "fuel"
				end
			end
		end
		if not offer and car.feed.fuel < 0.4 then
			offer, doing = "Call for a gas can", "can"
		end
	end
	-- Wheels turning and going nowhere, or lying on its side
	if car then
		local f, now = car.feed, os.clock()
		local over = car.root.CFrame.UpVector.Y < 0.45
		if math.abs(f.speed) > 1 or not (over or (f.gear ~= 0 and f.rpm > 2200)) then
			struggling = nil
		else
			struggling = struggling or now
		end
		if struggling and now - struggling > 3.5 then
			helpUntil = now + 15
		elseif math.abs(f.speed) > 3 then
			helpUntil = 0
		end
		if not offer and now < helpUntil then
			offer, doing = "Call a tow truck, $25", "rescue"
		end
	end
	if not job or not job.spot then
		line.Text = ""
		act.Visible, act.Text = offer ~= nil, (offer or "") .. key
		return
	end
	local at = if car then car.root.Position else workspace.CurrentCamera.Focus.Position
	local metres = ((job.spot - at) * Vector3.new(1, 0, 1)).Magnitude * 0.28
	local feet = metres * 3.281
	local far = if feet < 1000
		then ("%d ft"):format(math.round(feet / 50) * 50)
		else ("%.1f mi"):format(metres / 1609)
	line.Text = ("%s: %s, %s"):format(
		if job.stops > 2 then ("Stop %d of %d"):format(job.at, job.stops) else ACT[job.act],
		job.name,
		far
	)
	if car and metres < 16 then
		act.Visible, act.Text, doing = true, ACT[job.act] .. key, "here"
	else
		act.Visible, act.Text = offer ~= nil, (offer or "") .. key
	end
end

-- For tests: which offer is of this kind
function Board.pick(kind: string?): number
	for i, o in offers do
		if o.kind == kind then
			return i
		end
	end
	return 1
end

-- For tests: what the board knows, and pressing things on it
function Board.probe(what: string, value: any?): any
	if what == "page" then
		page = value
		draw()
	elseif what == "take" then
		ask("take", offers[value or 1] and offers[value or 1].id)
	elseif what == "button" then
		return ("button %s '%s' does %s; %s"):format(
			tostring(act.Visible),
			act.Text,
			doing,
			line.Text
		)
	elseif what ~= "state" then
		ask(what, value)
	end
	local job = state.job
	return ("$%s, level %s, %d offers, job %s"):format(
		tostring(state.money),
		tostring(state.level),
		#offers,
		if job then ("%s %d/%d %s"):format(job.title, job.at, job.stops, job.name) else "none"
	)
end

return Board
