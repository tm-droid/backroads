--!strict
-- Walls and roofs wear a coarser picture the further off they stand, and roofs turn white when snow lies
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Models = require(ReplicatedStorage.Shared.Models)

local Distance = {}
local ENDS = { 50, 170 } -- studs, where the next coarser picture takes over
local parts: { BasePart } = {}
local worn: { [BasePart]: number } = {}
local turn = 0
-- Roofs under snow, with what they were before
local ROOFS = { Roof = true, Tar = true, Tin = true, TinRust = true }
local white: { [BasePart]: { material: Enum.Material, colour: Color3 } } = {}

-- Only what faces up: the same tin also clads walls
local function flat(part: BasePart): boolean
	return ROOFS[part.Name] == true and part.Size.Y < 0.9 * math.max(part.Size.X, part.Size.Z)
end
local function cover(part: BasePart, on: boolean)
	local was = white[part]
	if on and not was then
		white[part] = { material = part.Material, colour = part.Color }
		local old = part:FindFirstChildOfClass("SurfaceAppearance")
		if old then
			old:Destroy()
		end
		part.Material, part.Color = Enum.Material.Snow, Color3.fromRGB(236, 240, 246)
	elseif was and not on then
		white[part] = nil
		part.Material, part.Color = was.material, was.colour
		worn[part] = 0
		task.spawn(Models.dress, part)
	end
end

local function away(part: BasePart, eye: Vector3): number
	local p, half = part.CFrame:PointToObjectSpace(eye), part.Size / 2
	return (p - p:Max(-half):Min(half)).Magnitude
end

function Distance.start()
	local town = workspace:WaitForChild("Town", 600) :: Instance
	local function add(o: Instance)
		if o:IsA("BasePart") and o:GetAttribute("Skin") then
			table.insert(parts, o)
			worn[o] = 0
		end
	end
	town.DescendantAdded:Connect(add)
	town.DescendantRemoving:Connect(function(o)
		if worn[o :: any] then
			worn[o :: any] = nil
			white[o :: any] = nil
			local i = table.find(parts, o :: any)
			if i then
				parts[i] = parts[#parts]
				parts[#parts] = nil
			end
		end
	end)
	for _, o in town:GetDescendants() do
		if not worn[o :: any] then
			add(o)
		end
	end
end

-- A few each frame: all of them come round about twice a second
function Distance.step()
	local eye = workspace.CurrentCamera.CFrame.Position
	local snow = workspace:GetAttribute("Snow") or 0
	for _ = 1, math.min(#parts, 40) do
		turn = turn % #parts + 1
		local part = parts[turn]
		-- It lies on a cold roof before the road, and slides off a little later than it came
		if flat(part) and (snow > 0.3) ~= (white[part] ~= nil) and (snow > 0.3 or snow < 0.2) then
			cover(part, snow > 0.3)
		end
		local now = worn[part]
		local d = away(part, eye)
		-- Some slack, so that nothing flickers between two at the border
		local want = 0
		for i, limit in ENDS do
			if d > limit * (if now >= i then 0.9 else 1.1) then
				want = i
			end
		end
		if want ~= now and part:FindFirstChildOfClass("SurfaceAppearance") then
			worn[part] = want
			task.spawn(Models.far, part, want)
		end
	end
end

return Distance
