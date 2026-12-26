--!strict
-- A low sun straight ahead: the dirt on the screen lights up, the eye closes down and the dash goes dark. Folding the
-- visor into the way of it, a roof, a hill or a house takes it off again.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local Models = require(ReplicatedStorage:WaitForChild("Shared").Models)
local Driver = require(script.Parent.Driver)
local Glow = require(script.Parent.Glow)
local View = require(script.Parent.View)
local Visuals = require(script.Parent.Visuals)

local Glare = {}
Glare.level = 0
local PAST = 0.9984 -- cosine of how far a line may miss the measured points of the screen
local goal, since = 0, 1
local grade: ColorCorrectionEffect? = nil
local glow: ImageLabel? = nil
local screens: { [string]: { Vector3 } } = {}

-- The points models/export.py measured on the windscreen, in the car's own space
local function screen(kind: string): { Vector3 }
	local known = screens[kind]
	if not known then
		known = {}
		local template = Models.get(kind)
		local text = template and template:GetAttribute("Screen")
		if type(text) == "string" then
			for _, p in HttpService:JSONDecode(text).at do
				if p ~= 0 then
					table.insert(known, Vector3.new(p[1], p[2], p[3]))
				end
			end
		end
		screens[kind] = known
	end
	return known
end

-- Whether a line from the eye goes through the box a part fills
local function crosses(part: BasePart, eye: Vector3, way: Vector3): boolean
	local p, d = part.CFrame:PointToObjectSpace(eye), part.CFrame:VectorToObjectSpace(way)
	local half = part.Size / 2
	local near, far = 0, math.huge
	for _, axis in { "X", "Y", "Z" } do
		local o, v, h = (p :: any)[axis], (d :: any)[axis], (half :: any)[axis]
		if math.abs(v) < 1e-5 then
			if math.abs(o) > h then
				return false
			end
		else
			local a, b = (-h - o) / v, (h - o) / v
			near, far = math.max(near, math.min(a, b)), math.min(far, math.max(a, b))
		end
	end
	return near < far
end

-- How much of the sun reaches the driver's eyes through the windscreen, 0 to 1
local function reach(car: Visuals.Car, eye: Vector3, sun: Vector3): number
	local up = sun.Y
	local bright = math.clamp((up + 0.02) / 0.05, 0, 1) * math.clamp((0.62 - up) / 0.30, 0, 1)
	local cloud =
		math.max(workspace:GetAttribute("Cloud") or 0, 0.95 * (workspace:GetAttribute("Rain") or 0))
	bright *= math.clamp((0.75 - cloud) / 0.2, 0, 1) * (1 - math.min(
		1,
		1.5 * (workspace:GetAttribute("Fog") or 0)
	))
	if bright <= 0 then
		return 0
	end
	local base = car.root.CFrame * car.origin
	local at, way = base:PointToObjectSpace(eye), base:VectorToObjectSpace(sun)
	local through = false
	for _, p in screen(car.kind) do
		if (p - at).Unit:Dot(way) > PAST then
			through = true
			break
		end
	end
	if not through then
		return 0
	end
	local rule = RaycastParams.new()
	rule.FilterDescendantsInstances = { car.model, Players.LocalPlayer.Character :: any }
	if workspace:Raycast(eye, sun * 3000, rule) then
		return 0
	end
	for name, mover in car.movers do
		if string.sub(name, 1, 5) == "Visor" then
			for _, w in mover.welds do
				if w.weld.Part1 and crosses(w.weld.Part1, eye, sun) then
					return bright * 0.12
				end
			end
		end
	end
	return bright
end

function Glare.start()
	local effect = Instance.new("ColorCorrectionEffect")
	effect.Name, effect.Enabled = "Glare", false
	effect.Parent = workspace.CurrentCamera
	grade = effect
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.IgnoreGuiInset, gui.ResetOnSpawn, gui.DisplayOrder = "Glare", true, false, -10
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency, label.AnchorPoint = 1, Vector2.new(0.5, 0.5)
	label.SizeConstraint, label.Visible = Enum.SizeConstraint.RelativeYY, false
	label.ImageContent = Glow.picture()
	label.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	glow = label
end

function Glare.step(dt: number)
	local effect, label = grade, glow
	if not (effect and label) then
		return
	end
	local camera, car = workspace.CurrentCamera, Driver.ride
	local sun = Lighting:GetSunDirection()
	since += dt
	if since > 0.08 then
		since = 0
		goal = if car
				and car.ready
				and View.inside
				and not View.free
			then reach(car, camera.CFrame.Position, sun)
			else 0
	end
	-- The eye shuts quickly and opens slowly
	local pace = if goal > Glare.level then 7 else 1.8
	Glare.level += (goal - Glare.level) * (1 - math.exp(-pace * dt))
	-- Looking away from it helps
	local facing = math.max(0, camera.CFrame.LookVector:Dot(sun))
	local felt = Glare.level * facing ^ 3
	effect.Enabled = felt > 0.01
	effect.Brightness, effect.Contrast = 0.05 * felt, 0.20 * felt
	effect.TintColor = Color3.new(1, 1 - 0.05 * felt, 1 - 0.14 * felt)
	local at, seen = camera:WorldToViewportPoint(camera.CFrame.Position + sun * 1000)
	label.Visible = seen and felt > 0.01
	if label.Visible then
		local view = camera.ViewportSize
		label.Position = UDim2.fromScale(at.X / view.X, at.Y / view.Y)
		label.Size = UDim2.fromScale(2.6, 2.6)
		label.ImageColor3 = Color3.fromRGB(255, 236, 204)
		label.ImageTransparency = 1 - 0.85 * felt
	end
end

return Glare
