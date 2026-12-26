--!strict
--[[
Look at a switch, lever or handle in the car and click it: it works. Where each one is comes from the model itself
(models/export.py writes the spots), so every vehicle gets this without a list of its own.
Controls that do nothing yet are left out, so that the name on screen is always the truth.
]]
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Models = require(ReplicatedStorage:WaitForChild("Shared").Models)
local Driver = require(script.Parent.Driver)
local View = require(script.Parent.View)
local Visuals = require(script.Parent.Visuals)

local Reach = {}
local ARM = 4.6 -- studs, about 1.3 m from the eyes
local AIM = math.cos(math.rad(3.6))
local TAP = math.cos(math.rad(6)) -- a finger is wider than a mouse pointer
local INK = Color3.fromRGB(240, 236, 226)

type Spot = { use: string, at: Vector3, part: string }
type Work = {
	name: string,
	any: boolean?,
	says: ((Visuals.Car) -> string)?, -- how it is set now
	click: (Visuals.Car, number) -> (),
}

local spots: { Spot } = {}
local was: Visuals.Car? = nil
local aimed: Spot? = nil
local dot: Frame
local words: TextLabel

local function cycle(kind: string, high: number)
	return function(car: Visuals.Car, by: number)
		local now = (car.cabin :: any)[kind] :: number
		Driver.use({ kind = kind, value = (now + by) % (high + 1) })
	end
end
local function flick(kind: string, index: number?)
	return function()
		Driver.use({ kind = kind, index = index })
	end
end
local function gears(_: Visuals.Car, by: number)
	Driver.press(if by > 0 then Enum.KeyCode.E else Enum.KeyCode.Q)
end
local function volume(car: Visuals.Car, by: number)
	Driver.use({ kind = "volume", value = car.cabin.volume + 0.125 * by })
end

-- by is 1 for a left click and -1 for a right click. any: passengers may use it too
local WORK: { [string]: Work } = {
	key = {
		name = "Ignition",
		click = function()
			Driver.press(Enum.KeyCode.I)
		end,
	},
	gear = { name = "Gear lever", click = gears },
	handbrake = {
		name = "Parking brake",
		click = function()
			Driver.parked = not Driver.parked
		end,
	},
	fourwheel = {
		name = "Four-wheel drive",
		click = function()
			Driver.press(Enum.KeyCode.Y)
		end,
	},
	lights = { name = "Lights", click = cycle("lights", 2) },
	wipers = { name = "Wipers", click = cycle("wipers", 3) },
	indicator = {
		name = "Turn signal",
		click = function(_, by)
			Driver.use({ kind = "indicator", value = -by })
		end,
	},
	hazard = { name = "Hazard lights", click = flick("hazard") },
	radio = { name = "Radio", any = true, click = cycle("radio", 4) },
	tune = { name = "Tuning", any = true, click = cycle("radio", 4) },
	tuner = { name = "Tuning", any = true, click = cycle("radio", 4) },
	volume = { name = "Volume", any = true, click = volume },
	fan = {
		name = "Blower",
		any = true,
		says = function(car)
			return if car.cabin.fan == 0 then "off" else tostring(car.cabin.fan)
		end,
		click = cycle("fan", 4),
	},
	temp = {
		name = "Heat",
		any = true,
		says = function(car)
			return ({ "cold", "cool", "warm", "hot", "full" })[car.cabin.temp + 1]
		end,
		click = cycle("temp", 4),
	},
	mode = {
		name = "Blow at",
		any = true,
		says = function(car)
			return ({ "the glass", "the face", "the feet" })[car.cabin.mode + 1]
		end,
		click = cycle("mode", 2),
	},
	dome = { name = "Interior light", any = true, click = flick("dome") },
	glovebox = { name = "Glove box", any = true, click = flick("glovebox") },
	rearwindow = { name = "Rear window", any = true, click = flick("rear") },
	bonnet = { name = "Hood release", click = flick("bonnet") },
}
local SIDES = { "Driver's", "Passenger", "Rear left", "Rear right" }
for i, side in SIDES do
	WORK["door" .. i] = { name = side .. " door", any = true, click = flick("door", i) }
	WORK["window" .. i] = {
		name = side .. " window",
		any = true,
		click = function(car: Visuals.Car, by: number)
			local now = car.cabin.windows[i]
			-- Left click opens it all the way or shuts it, right click moves it a quarter
			local goal = if by > 0 then (if now > 0.5 then 0 else 1) else (now + 0.25) % 1.25
			Driver.use({ kind = "window", index = i, value = goal })
		end,
	}
end

local function work(spot: Spot): Work?
	if string.sub(spot.use, 1, 5) == "visor" then
		return {
			name = "Sun visor",
			any = true,
			click = flick("visor", if spot.at.X < 0 then 1 else 2),
		}
	end
	local w = WORK[spot.use]
	if not w or (Driver.seat ~= 1 and not w.any) then
		return nil
	end
	-- Passengers have only their own door and window
	local own = tonumber(string.match(spot.use, "^%a+(%d)$"))
	return if own and Driver.seat ~= 1 and own ~= Driver.seat then nil else w
end

local function fit(car: Visuals.Car)
	table.clear(spots)
	local template = Models.get(car.kind)
	local text = template and template:GetAttribute("Uses")
	if type(text) == "string" then
		for _, u in HttpService:JSONDecode(text) do
			table.insert(
				spots,
				{ use = u.use, at = Vector3.new(u.at[1], u.at[2], u.at[3]), part = u.part }
			)
		end
	end
end

-- The nearest of a control's places: a hood has a latch outside as well as the lever inside
local function nearest(car: Visuals.Car, use: string): Vector3?
	local base, eye = car.root.CFrame * car.origin, workspace.CurrentCamera.CFrame.Position
	local best, found = ARM, nil :: Vector3?
	for _, spot in spots do
		if spot.use == use and work(spot) then
			local mover = car.movers[spot.part]
			local at = base * (if mover and mover.at then mover.at else CFrame.identity) * spot.at
			if (at - eye).Magnitude < best then
				best, found = (at - eye).Magnitude, at
			end
		end
	end
	return found
end

local function find(car: Visuals.Car, from: Vector3, along: Vector3, aim: number): Spot?
	local base = car.root.CFrame * car.origin
	local best, found = aim, nil :: Spot?
	for _, spot in spots do
		local mover = car.movers[spot.part]
		local at = base * (if mover and mover.at then mover.at else CFrame.identity) * spot.at
		local off = at - from
		if off.Magnitude < ARM then
			local close = off.Unit:Dot(along)
			if close > best and work(spot) then
				best, found = close, spot
			end
		end
	end
	return found
end

local function click(by: number)
	local car, spot = Driver.ride, aimed
	local w = spot and work(spot)
	if car and spot and w then
		if spot.use == "horn" then
			return
		end
		w.click(car, by)
	end
end

-- For the tests: what is under the pointer now
function Reach.name(): string?
	local w = aimed and work(aimed)
	local car = Driver.ride
	return w and w.name .. (if w.says and car then ": " .. w.says(car) else "")
end
Reach.click = click
-- Turn the head to a control, as the tests do
function Reach.aim(use: string): boolean
	local car = Driver.ride
	local at = car and nearest(car, use)
	if car and at then
		local eye = workspace.CurrentCamera.CFrame.Position
		local way = (car.root.CFrame * car.origin):VectorToObjectSpace(at - eye).Unit
		View.yaw, View.pitch = math.atan2(-way.X, -way.Z), math.asin(way.Y)
	end
	return at ~= nil
end
function Reach.uses(): { string }
	local list = {}
	for _, spot in spots do
		if work(spot) and not table.find(list, spot.use) then
			table.insert(list, spot.use)
		end
	end
	return list
end

function Reach.start()
	local screen = Instance.new("ScreenGui")
	screen.Name, screen.ResetOnSpawn, screen.IgnoreGuiInset = "Reach", false, true
	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	dot = Instance.new("Frame")
	dot.AnchorPoint, dot.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	dot.Size, dot.BorderSizePixel = UDim2.fromOffset(5, 5), 0
	dot.BackgroundColor3, dot.BackgroundTransparency, dot.Visible = INK, 0.15, false
	local round = Instance.new("UICorner")
	round.CornerRadius, round.Parent = UDim.new(1, 0), dot
	dot.Parent = screen
	words = Instance.new("TextLabel")
	words.AnchorPoint, words.Position = Vector2.new(0.5, 0), UDim2.new(0.5, 0, 0.5, 14)
	words.Size, words.BackgroundTransparency = UDim2.fromOffset(300, 22), 1
	words.FontFace =
		Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.SemiBold)
	words.TextSize, words.TextColor3, words.TextStrokeTransparency = 18, INK, 0.6
	words.Text, words.Parent = "", screen
	UserInputService.InputBegan:Connect(function(input, taken)
		if taken or View.busy then
			return
		end
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.KeyCode == Enum.KeyCode.ButtonR3
		then
			click(1)
		elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
			click(-1)
		end
	end)
	UserInputService.TouchTap:Connect(function(places, taken)
		local car = Driver.ride
		if taken or View.busy or not View.inside or not car then
			return
		end
		local ray = workspace.CurrentCamera:ScreenPointToRay(places[1].X, places[1].Y)
		aimed = find(car, ray.Origin, ray.Direction, TAP)
		click(1)
	end)
end

function Reach.step()
	local car = Driver.ride
	if car ~= was then
		was = car
		table.clear(spots)
	end
	aimed = nil
	if car and car.ready and View.inside and not View.free and not View.busy then
		if #spots == 0 then
			fit(car)
		end
		local look = workspace.CurrentCamera.CFrame
		aimed = find(car, look.Position, look.LookVector, AIM)
	end
	local name = Reach.name()
	dot.Visible, words.Text = name ~= nil, name or ""
end

return Reach
