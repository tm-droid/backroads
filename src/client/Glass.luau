--!strict
-- The mist on the inside of the windscreen (shared/Drive/Mist.luau says how much): a thin sheet over the points that
-- models/export.py measured on the real glass. It clears from the vents at the foot of the screen outwards.
local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Models = require(Shared.Models)
local Mist = require(Shared.Drive.Mist)
local Driver = require(script.Parent.Driver)
local Visuals = require(script.Parent.Visuals)

local Glass = {}
local THICK = 0.72 -- how much the worst of it hides
local INSIDE = 0.035 -- studs behind the outer face
local TONE = Color3.fromRGB(196, 204, 208)

type Sheet =
	{ mesh: EditableMesh, part: MeshPart, mid: Vector3, inks: { number }, hold: { number } }
local sheet: Sheet? = nil
local was: Visuals.Car? = nil
local levels: { [Visuals.Car]: number } = setmetatable({}, { __mode = "k" }) :: any
local shown = -1
Glass.level = 0

local function drop()
	if sheet then
		sheet.part:Destroy()
		sheet.mesh:Destroy()
		sheet = nil
	end
end

local function make(kind: string): Sheet?
	local template = Models.get(kind)
	local text = template and template:GetAttribute("Screen")
	if type(text) ~= "string" then
		return nil
	end
	local data = HttpService:JSONDecode(text)
	local cols, rows = data.cols, data.rows
	local at: { [number]: Vector3 } = {}
	local mid, count = Vector3.zero, 0
	for i, p in data.at do
		if p ~= 0 then
			at[i] = Vector3.new(p[1], p[2], p[3]) - Vector3.new(p[4], p[5], p[6]) * INSIDE
			mid += at[i]
			count += 1
		end
	end
	if count < 20 then
		return nil
	end
	mid /= count
	-- One more point past each edge, so that it runs in under the frame
	local more: { [number]: Vector3 } = {}
	for r = 0, rows - 1 do
		for c = 0, cols - 1 do
			local i = r * cols + c + 1
			if at[i] then
				continue
			end
			for _, step in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
				local c1, r1 = c + step[1], r + step[2]
				local c2, r2 = c1 + step[1], r1 + step[2]
				if c2 >= 0 and c2 < cols and r2 >= 0 and r2 < rows then
					local a, b = at[r1 * cols + c1 + 1], at[r2 * cols + c2 + 1]
					if a and b then
						more[i] = a * 2 - b
						break
					end
				end
			end
		end
	end
	for i, p in more do
		at[i] = p
	end
	local mesh = AssetService:CreateEditableMesh()
	local points: { [number]: number } = {}
	local inks: { [number]: number } = {}
	local list, hold = {}, {}
	for i, p in at do
		points[i] = mesh:AddVertex(p - mid)
		inks[i] = mesh:AddColor(TONE, 0)
		local x = ((i - 1) % cols) / (cols - 1) * 2 - 1
		local y = ((i - 1) // cols) / (rows - 1)
		local far = math.sqrt((math.abs(x) - 0.42) ^ 2 * 1.3 + y * y)
		table.insert(list, inks[i])
		table.insert(
			hold,
			math.clamp(1 - far / 1.1, 0, 1) + 0.16 * math.noise(x * 4.3, y * 3.1, 5.5)
		)
	end
	for r = 0, rows - 2 do
		for c = 0, cols - 2 do
			local a = r * cols + c + 1
			local b, d, e = a + 1, a + cols, a + cols + 1
			for _, t in { { a, b, e }, { a, e, d } } do
				if points[t[1]] and points[t[2]] and points[t[3]] then
					local f = mesh:AddTriangle(points[t[1]], points[t[2]], points[t[3]])
					mesh:SetFaceColors(f, { inks[t[1]], inks[t[2]], inks[t[3]] })
				end
			end
		end
	end
	local part = AssetService:CreateMeshPartAsync(
		Content.fromObject(mesh),
		{ CollisionFidelity = Enum.CollisionFidelity.Box }
	)
	part.Name, part.DoubleSided, part.CastShadow = "Mist", true, false
	part.Material, part.Color, part.Transparency =
		Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), 0.02
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Parent = workspace.CurrentCamera
	return { mesh = mesh, part = part, mid = mid, inks = list, hold = hold }
end

local fitting = false
function Glass.step(dt: number)
	local car = Driver.ride
	if car ~= was then
		was = car
		shown = -1
		drop()
	end
	if not car or not car.ready then
		return
	end
	local rain, snow = workspace:GetAttribute("Rain") or 0, workspace:GetAttribute("Snowing") or 0
	local wet = math.max(rain, 0.6 * snow, 0.5 * (workspace:GetAttribute("Fog") or 0))
	local outside = Mist.outside(workspace:GetAttribute("Clock") or 12, rain, snow)
	local people = if car.model:GetAttribute("Rider") then 2 else 1
	-- An engine nobody has started yet has had all night to mist the glass
	local level = levels[car] or Mist.goal(car.cabin, 20, outside, wet, 0) * 0.5
	level = Mist.step(level, car.cabin, car.feed.heat, outside, wet, people, math.min(dt, 0.2))
	levels[car], Glass.level = level, level
	if not sheet then
		if level < 0.02 or fitting then
			return
		end
		fitting = true
		task.spawn(function()
			local ok, made = pcall(make, car.kind)
			fitting = false
			if not ok then
				warn("no mist: " .. tostring(made))
				levels[car] = 0
			elseif made and was == car and not sheet then
				sheet = made
			elseif made then
				made.part:Destroy()
				made.mesh:Destroy()
			end
		end)
		return
	end
	local s = sheet :: Sheet
	s.part.CFrame = car.root.CFrame * car.origin * CFrame.new(s.mid)
	if math.abs(level - shown) > 0.004 then
		shown = level
		for i, ink in s.inks do
			local a = math.clamp(level * 2.1 - s.hold[i], 0, 1)
			s.mesh:SetColorAlpha(ink, a * a * (3 - 2 * a) * THICK)
		end
	end
end
-- For the test tools
function Glass.set(level: number)
	if was then
		levels[was] = level
	end
end

return Glass
