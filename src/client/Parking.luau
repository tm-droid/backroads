--!strict
-- Draws the parked cars that server/Parking.luau put out: a fine copy beside you, lighter ones further off.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Models = require(Shared.Models)
local Shade = require(script.Parent.Shade)

local Parking = {}
local BESIDE, NEAR, FAR = 40, 170, 1100 -- studs
local SLACK = 1.12 -- past the line by this much before changing back, so that none flickers between two

type Shown = { level: string, body: Model? }
local shown: { [Model]: Shown } = {}
local since = 0

local function draw(place: Model, level: string): Model?
	local source = level ~= "" and Models.get(place.Name .. level)
	if not source and level ~= "" then
		source = Models.get(place.Name .. "Low")
	end
	local at, colour = place:GetAttribute("At"), place:GetAttribute("Colour")
	if not source or typeof(at) ~= "CFrame" then
		return nil
	end
	local new = source:Clone()
	for _, part in new:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			part.CastShadow = part.Name == "Paint"
			if part.Name == "Paint" and typeof(colour) == "Color3" then
				part.Color = colour
			end
		end
	end
	Models.soil(new, 0.1 + 0.8 * ((at.X * 0.137 + at.Z * 0.071) % 1) ^ 2)
	new.WorldPivot = CFrame.new()
	new:PivotTo(at)
	local under = level ~= "Park" and Shade.new(place.Name, new)
	if under then
		under.CFrame = Shade.at(at)
	end
	new.Parent = workspace.CurrentCamera
	return new
end

function Parking.step(dt: number)
	since += dt
	if since < 0.15 then
		return
	end
	since = 0
	local home = workspace:FindFirstChild("Parked")
	local shelf = ReplicatedStorage:FindFirstChild("Models")
	if not home or not shelf or not shelf:GetAttribute("Ready") then
		return
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	local changes = 0
	for _, place in home:GetChildren() do
		local at = place:GetAttribute("At")
		if typeof(at) ~= "CFrame" then
			continue
		end
		local s = shown[place :: Model]
		if not s then
			s = { level = "", body = nil }
			shown[place :: Model] = s
		end
		local far = (at.Position - eye).Magnitude
		local beside = BESIDE * (if s.level == "Near" then SLACK else 1)
		local near = NEAR * (if s.level == "Low" or s.level == "Near" then SLACK else 1)
		local edge = FAR * (if s.level ~= "" then SLACK else 1)
		local want = if far < beside
			then "Near"
			elseif far < near then "Low"
			elseif far < edge then "Park"
			else ""
		if want ~= s.level and changes < 4 then
			changes += 1
			local old = s.body
			-- Drawing can wait for a surface, and this runs again meanwhile: mark it first, so none is drawn twice
			s.level, s.body = want, nil
			local new = draw(place :: Model, want)
			if s.level == want then
				s.body = new
			elseif new then
				new:Destroy()
			end
			if old then
				old:Destroy()
			end
		end
	end
	for place, s in shown do
		if not place.Parent then
			if s.body then
				s.body:Destroy()
			end
			shown[place] = nil
		end
	end
end

return Parking
