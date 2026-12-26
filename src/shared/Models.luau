--!strict
--!native
--[[
Gives the visible model for a name: the uploaded one in ReplicatedStorage.Models when there is one.
Until then, in Studio only, the server builds each one from ServerStorage.ModelData
(tools/send_model.py), bakes it into plain content and puts it there, so players get finished parts.
A mesh that is only built, not baked, reaches players as a chequered box. Surfaces can't be baked, so
each player's side makes those itself, from SkinData.
Every part keeps attributes: Move (what it turns with), Pivot and Axis (studs, model space).
]]
local AssetService = game:GetService("AssetService")
local CollectionService = game:GetService("CollectionService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Look = require(script.Parent.Look)

local Models = {}
local skins: { [string]: SurfaceAppearance } = {}
local PLAYING = RunService:IsRunning()
local SERVER = PLAYING and RunService:IsServer()
local names: { [string]: Model } = {}
local images: { EditableImage } = {} -- selene: allow(unused_variable)

-- Set by tools/upload.luau while it puts the finished meshes and pictures on Roblox: takes what was built, the sort of
-- asset, a name for it and all of its data as text, and gives back the uploaded content
Models.send = nil :: ((source: any, sort: string, key: string, text: string) -> Content)?

-- Turn something built into plain content that costs no building memory and reaches players
local function bake(source: any, sort: string, key: string, text: () -> string): Content
	if Models.send then
		return Models.send(source, sort, key, text())
	end
	local content = Content.fromObject(source)
	if not PLAYING then
		return content
	end
	local result, baked = AssetService:CreateDataModelContentAsync(content)
	assert(result == Enum.CreateContentResult.Success, "could not bake: " .. tostring(result))
	source:Destroy()
	return baked
end

local function gather(folder: Instance): string
	local text = {}
	for i = 1, #folder:GetChildren() do
		text[i] = (folder:FindFirstChild(tostring(i)) :: StringValue).Value
	end
	return table.concat(text)
end

local function unpack(source: Instance): buffer
	local pixels = EncodingService:Base64Decode(buffer.fromstring(gather(source)))
	return if source:GetAttribute("Packed")
		then EncodingService:DecompressBuffer(pixels, Enum.CompressionAlgorithm.Zstd)
		else pixels
end

-- A picture a few times smaller, each pixel the average of those it stands for
local function shrink(pixels: buffer, side: number, by: number): (buffer, number)
	local new, share = side // by, 1 / (by * by)
	local small = buffer.create(new * new * 4)
	for y = 0, new - 1 do
		for x = 0, new - 1 do
			local r, g, b, a = 0, 0, 0, 0
			for v = 0, by - 1 do
				local row = ((y * by + v) * side + x * by) * 4
				for u = 0, by - 1 do
					local o = row + u * 4
					r += buffer.readu8(pixels, o)
					g += buffer.readu8(pixels, o + 1)
					b += buffer.readu8(pixels, o + 2)
					a += buffer.readu8(pixels, o + 3)
				end
			end
			local o = (y * new + x) * 4
			buffer.writeu8(small, o, r * share)
			buffer.writeu8(small, o + 1, g * share)
			buffer.writeu8(small, o + 2, b * share)
			buffer.writeu8(small, o + 3, a * share)
		end
	end
	return small, new
end

local maps: { [string]: Content } = {}
-- A published game shows what was uploaded. In Studio our own data comes first, so new work shows at once; set the
-- attribute Published on workspace to see there what players will see.
local UPLOADED = not RunService:IsStudio() or workspace:GetAttribute("Published") == true
Models.uploaded = UPLOADED
local function sent(key: string): string?
	local list = UPLOADED and ReplicatedStorage:FindFirstChild("SkinIds")
	return list and list:GetAttribute(key) :: string?
end
-- far: 0 is the picture itself, 1 a quarter of the size, 2 a sixteenth
local function map(key: string, wet: number, far: number?): Content?
	local id = key .. wet .. (if far and far > 0 then "@" .. far else "")
	-- Uploaded pictures bring smaller copies of themselves for far off. Only wet surfaces still have to be worked out
	local uploaded = sent(key)
	if uploaded and wet == 0 then
		return Content.fromUri(uploaded)
	end
	if not maps[id] then
		local data = (if PLAYING then ReplicatedStorage else ServerStorage):FindFirstChild(
			"SkinData"
		)
		-- They reach a player one by one too, and a surface without its roughness looks like chrome
		while data and #data:GetChildren() < (data:GetAttribute("Pieces") or 0) do
			task.wait()
		end
		local source = data and data:FindFirstChild(key)
		local pixels: buffer
		if uploaded then
			local from = AssetService:CreateEditableImageAsync(Content.fromUri(uploaded))
			pixels = from:ReadPixelsBuffer(Vector2.zero, from.Size)
			from:Destroy()
		elseif source then
			-- The pieces reach a player one by one
			while #source:GetChildren() < (source:GetAttribute("Pieces") or 0) do
				task.wait()
			end
			pixels = unpack(source)
		else
			return nil
		end
		local side = math.sqrt(buffer.len(pixels) / 4)
		if wet > 0 then
			-- Half the size is plenty for a wet sheen. Water fills the low, smooth spots first
			local half = side // 2
			local small = buffer.create(half * half * 4)
			for y = 0, half - 1 do
				for x = 0, half - 1 do
					local rough = buffer.readu8(pixels, (y * 2 * side + x * 2) * 4)
					local v = math.clamp(rough * (1 - 0.72 * wet) - 18 * wet, 14, 255) // 1
					buffer.writeu32(small, (y * half + x) * 4, 0xFF000000 + v * 0x10101)
				end
			end
			pixels, side = small, half
		end
		if far and far > 0 then
			pixels, side = shrink(pixels, side, 4 ^ far)
		end
		local size = Vector2.new(side, side)
		local image = AssetService:CreateEditableImage({ Size = size })
		if not image then
			warn("no memory left for the surface " .. id)
			return nil
		end
		table.insert(images, image)
		image:WritePixelsBuffer(Vector2.zero, size, pixels)
		maps[id] = Content.fromObject(image)
	end
	return maps[id]
end

-- Without this the engine now and then loses the roughness and shows plastic as polished metal
local dull: { [number]: Content } = {}
Models.PLAIN = { 0, 255, 165, 119, 74, 28 } -- the last four are tarmac without a roughness of its own, dry to soaked
local function flat(value: number): Content
	local uploaded = sent("plain_" .. value)
	if uploaded then
		return Content.fromUri(uploaded)
	end
	if not dull[value] then
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(8, 8) })
		assert(image, "no memory left for a plain picture")
		local b = buffer.create(256)
		for i = 0, 63 do
			buffer.writeu32(b, i * 4, 0xFF000000 + value * 0x10101)
		end
		image:WritePixelsBuffer(Vector2.zero, image.Size, b)
		table.insert(images, image)
		dull[value] = Content.fromObject(image)
	end
	return dull[value]
end

-- One plain picture, for the screen
function Models.picture(key: string): Content?
	return map(key, 0)
end

local making: { [string]: boolean } = {}
local failed: { [string]: boolean } = {}
local GLOWING = { bits = true, signs_lit = true } -- curtains with a lamp behind them, and lit signs
-- None is made before the models have all arrived: those come out wrong, the arrival screen hides the wait
local function settled()
	if not PLAYING or SERVER then
		return
	end
	local shelf = ReplicatedStorage:WaitForChild("Models")
	while not shelf:GetAttribute("Ready") do
		task.wait(0.2)
	end
	local ready = shelf:GetAttribute("Since") or os.clock()
	shelf:SetAttribute("Since", ready)
	while os.clock() - ready < 2 do
		task.wait(0.1)
	end
end
local function create(name: string, wet: number, far: number?): SurfaceAppearance?
	local colour = map(name .. "_c", 0, far)
	if not colour then
		return nil
	end
	local new = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = colour,
		NormalMap = map(name .. "_n", 0, far),
		-- Leaves are fully matt: with any shine at all they turn white when a low sun stands behind them
		RoughnessMap = if string.sub(name, 1, 5) == "leaf_"
			then flat(255)
			else map(name .. "_r", wet, far) or flat(Models.PLAIN[3 + math.round(wet * 3)]),
		MetalnessMap = flat(0),
		EmissiveMask = if GLOWING[name] then flat(255) else nil,
	})
	new:AddTag("Skin_" .. name .. wet) -- copies keep the tag, which is how they are found again
	return new
end
-- The engine throws a surface's finished picture away when the last car wearing it goes, and half of the time the next
-- one comes out as chrome. So one speck of each is always in view, too small and far to see: 8 cars out of 8 right with
-- this, 2 out of 8 without (26 Dec).
local specks: { MeshPart } = {}
local function hold(id: string)
	if not PLAYING or SERVER then
		return
	end
	local source = ReplicatedStorage.Models:FindFirstChildWhichIsA("MeshPart", true)
	if not source then
		return
	end
	local speck = source:Clone()
	speck:ClearAllChildren()
	for name in speck:GetAttributes() do
		speck:SetAttribute(name, nil)
	end
	speck.Name, speck.Size, speck.Color, speck.Transparency =
		id, Vector3.one * 0.05, Color3.new(1, 1, 1), 0
	speck.Anchored, speck.CanCollide, speck.CanQuery, speck.CanTouch, speck.CastShadow =
		true, false, false, false, false
	skins[id]:Clone().Parent = speck
	speck.Parent = workspace.CurrentCamera
	table.insert(specks, speck)
	if #specks == 1 then
		RunService.RenderStepped:Connect(function()
			local at = workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -300)
			for _, s in specks do
				s.CFrame = at
			end
		end)
	end
end
local function skin(name: string, wetness: number?, far: number?): SurfaceAppearance?
	local wet = wetness or 0
	local id = name .. wet .. (if far and far > 0 then "@" .. far else "")
	-- Many parts ask at once while the pictures are still arriving: the first makes it, the rest wait
	while making[id] do
		task.wait()
	end
	if failed[id] then
		return nil
	end
	if not skins[id] then
		making[id] = true
		settled()
		-- Whatever goes wrong, the others waiting for it must not wait for ever
		local fine, first = pcall(create, name, wet, far)
		making[id] = nil
		if not fine then
			failed[id] = true
			warn("surface " .. id .. ": " .. tostring(first))
			return nil
		elseif not first then
			return nil
		end
		skins[id] = first
		hold(id)
	end
	return skins[id]
end

local function vec(a: { number }?): Vector3?
	return if a then Vector3.new(a[1], a[2], a[3]) else nil
end

-- shaded: whether the mesh needs its own colours; under a surface the engine ignores them
local function mesh(d: any, solid: boolean, shaded: boolean, key: string): MeshPart
	local m = AssetService:CreateEditableMesh()
	local lo, hi = Vector3.one * 1e9, Vector3.one * -1e9
	for i = 1, #d.v, 3 do
		local p = Vector3.new(d.v[i], d.v[i + 1], d.v[i + 2])
		lo, hi = lo:Min(p), hi:Max(p)
	end
	local mid = (lo + hi) / 2
	local v, n, c, u = {}, {}, {}, {}
	for i = 1, #d.v, 3 do
		table.insert(v, m:AddVertex(Vector3.new(d.v[i], d.v[i + 1], d.v[i + 2]) - mid))
	end
	for i = 1, #d.n, 3 do
		table.insert(n, m:AddNormal(Vector3.new(d.n[i], d.n[i + 1], d.n[i + 2]).Unit))
	end
	if not shaded then
		c = {}
	elseif d.tinted then
		for i = 1, #d.c, 3 do
			table.insert(c, m:AddColor(Color3.new(d.c[i], d.c[i + 1], d.c[i + 2]), 1))
		end
	else
		for i, shade in d.c do
			c[i] = m:AddColor(Color3.new(shade, shade * 0.985, shade * 0.97), 1) -- shade towards a warm dark
		end
	end
	for i = 1, #d.u, 2 do
		table.insert(u, m:AddUV(Vector2.new(d.u[i], d.u[i + 1])))
	end
	local f = d.f
	for i = 1, #f, 12 do
		local t = m:AddTriangle(v[f[i] + 1], v[f[i + 1] + 1], v[f[i + 2] + 1])
		m:SetFaceNormals(t, { n[f[i + 3] + 1], n[f[i + 4] + 1], n[f[i + 5] + 1] })
		if shaded then
			m:SetFaceColors(t, { c[f[i + 6] + 1], c[f[i + 7] + 1], c[f[i + 8] + 1] })
		end
		m:SetFaceUVs(t, { u[f[i + 9] + 1], u[f[i + 10] + 1], u[f[i + 11] + 1] })
	end
	local function text(): string
		local all = { tostring(shaded), tostring(d.tinted) }
		for _, list in { d.v, d.n, d.c, d.u, d.f } do
			table.insert(all, table.concat(list, " "))
		end
		return table.concat(all, "|")
	end
	local fidelity = if solid
		then Enum.CollisionFidelity.PreciseConvexDecomposition
		else Enum.CollisionFidelity.Box
	local part = AssetService:CreateMeshPartAsync(
		bake(m, "Mesh", key, text),
		{ CollisionFidelity = fidelity }
	)
	part.CFrame = CFrame.new(mid)
	return part
end

-- A picture for whole bodies, baked on the server: it reaches players finished and costs them no building memory
local baked: { [string]: Content } = {}
local function painted(name: string): Content?
	local data = ServerStorage:FindFirstChild("BodyData")
	local source = data and data:FindFirstChild(name .. "_t")
	if not baked[name] and source then
		local pixels = unpack(source)
		local side = math.sqrt(buffer.len(pixels) / 4)
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(side, side) })
		if not image then
			return nil
		end
		image:WritePixelsBuffer(Vector2.zero, image.Size, pixels)
		baked[name] = bake(image, "Image", name, function()
			return gather(source)
		end)
	end
	return baked[name]
end

-- Pictures laid on the road: dark tracks and cracks, with the tarmac showing through
local LAID = { wear = true, scars = true, ruts = true, under = true, paint = true, grime = true }
-- Give a part its surface
local function dress(part: BasePart)
	local name = part:GetAttribute("Skin")
	local surface = name and not part:FindFirstChildOfClass("SurfaceAppearance") and skin(name)
	-- Fetching it takes a while: rain or snow may have given the part its surface meanwhile
	if
		surface
		and not part:FindFirstChildOfClass("SurfaceAppearance")
		and part.Material ~= Enum.Material.Snow
	then
		local s = surface:Clone()
		s.Color = part.Color
		s.EmissiveStrength = 0
		if
			string.sub(name, 1, 5) == "leaf_"
			or LAID[name]
			or string.sub(part.Name, -4) == "Hair"
		then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		s.Parent = part
		if LAID[name] then
			part.Transparency = if name == "grime" then part:GetAttribute("Soil") or 0.5 else 0
		end
	end
end

-- Skins are darker than white, so the colour under them is lifted to come out right
local LIFT = { vinyl = 1.16, plastic = 1.14, headliner = 1.14, cloth = 1.28, carpet = 1.45 }
local function tint(rgb: { number }, name: string?): Color3
	local k = (name and LIFT[name] or 1) / 255
	return Color3.new(math.min(1, rgb[1] * k), math.min(1, rgb[2] * k), math.min(1, rgb[3] * k))
end

-- A material Look doesn't list: go by its finish in Blender
local function plain(d: any): Look.Look
	local clear = 1 - (d.alpha or 1)
	local metal = (d.metal or 0) >= 0.5
	return {
		material = if metal then Enum.Material.Metal else Enum.Material.SmoothPlastic,
		colour = Color3.new(1, 1, 1),
		shine = if metal then 0.12 elseif (d.rough or 1) < 0.2 then 0.12 else 0,
		clear = clear,
	}
end

local rested = 0
local function build(name: string, source: Instance, solid: boolean): Model
	local model = Instance.new("Model")
	model.Name = name
	local data = HttpService:JSONDecode(gather(source))
	if data[1].mirrors then
		model:SetAttribute("Mirrors", HttpService:JSONEncode(data[1].mirrors))
	end
	if data[1].screen then
		data[1].screen.wipers = data[1].wipers
		model:SetAttribute("Screen", HttpService:JSONEncode(data[1].screen))
	end
	if data[1].uses then
		model:SetAttribute("Uses", HttpService:JSONEncode(data[1].uses))
	end
	for _, s in data[1].solids or {} do
		local block = Instance.new("Part")
		block.Name = "Solid"
		block.Size, block.CFrame = vec(s.size) :: Vector3, CFrame.new(vec(s.at) :: Vector3)
		block.Anchored, block.Transparency, block.CanTouch, block.CastShadow = true, 1, false, false
		block.Parent = model
	end
	for i, d in data do
		local look = Look[d.mat] or plain(d)
		local part = mesh(d, solid, look.skin == nil, name .. "_" .. i)
		part.Name = d.mat
		part.Color = if d.rgb and not look.own then tint(d.rgb, look.skin) else look.colour
		part.Material = look.material or Enum.Material.SmoothPlastic
		part.Reflectance, part.Transparency = look.shine or 0, look.clear or 1 - (d.alpha or 1)
		if look.laid then
			part.Transparency = 1 -- bare it is a white strip, so it waits for its picture
		end
		part.CastShadow = part.Transparency < 0.5 and not look.laid
		part.DoubleSided = look.twoSided or false
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, solid, false, solid
		part.Massless = not solid
		part:SetAttribute("Move", d.name)
		part:SetAttribute("Pivot", vec(d.pivot))
		part:SetAttribute("Axis", vec(d.axis))
		for _, name in { "sweep", "top", "open", "travel", "parent", "lamp" } do
			if d[name] then
				part:SetAttribute(
					string.upper(string.sub(name, 1, 1)) .. string.sub(name, 2),
					d[name]
				)
			end
		end
		part:SetAttribute("Skin", look.skin)
		local picture = look.picture and painted(look.picture)
		if picture then
			(part :: any).TextureContent = picture
		end
		if not PLAYING and not Models.send then
			dress(part)
		end
		part.Parent = model
		-- Give way now and then, by the clock: a wait for every few parts added up to most of the loading time
		if os.clock() - rested > 0.15 then
			task.wait()
			rested = os.clock()
		end
	end
	return model
end

local function fromData(name: string): Model?
	local data = ServerStorage:FindFirstChild("ModelData")
	local source = data and data:FindFirstChild(name)
	if not source or not RunService:IsStudio() then
		return nil
	end
	local ok, result = pcall(build, name, source, source:GetAttribute("Solid") == true)
	if not ok then
		warn("could not build " .. name .. ": " .. tostring(result))
		return nil
	end
	return result
end

-- Server, at the start: put every model that isn't uploaded yet where players can find it.
function Models.prepare()
	local shelf = ReplicatedStorage:FindFirstChild("Models")
	if not shelf then
		shelf = Instance.new("Folder")
		shelf.Name = "Models"
		shelf.Parent = ReplicatedStorage
	end
	local surfaces = ServerStorage:FindFirstChild("SkinData")
	if surfaces and RunService:IsStudio() then
		for _, s in surfaces:GetChildren() do
			s:SetAttribute("Pieces", #s:GetChildren())
		end
		surfaces:SetAttribute("Pieces", #surfaces:GetChildren())
		surfaces.Parent = ReplicatedStorage
	end
	local data = ServerStorage:FindFirstChild("ModelData")
	if data then
		shelf:SetAttribute("Total", #data:GetChildren())
		-- Several at once: the engine works on finished meshes while the next ones are being put together
		local list, busy = data:GetChildren(), 0
		for _ = 1, 6 do
			busy += 1
			task.spawn(function()
				while #list > 0 do
					local source = table.remove(list) :: Instance
					local old = shelf:FindFirstChild(source.Name)
					if not UPLOADED and old then
						old:Destroy()
						old = nil
					end
					if not old then
						local model = fromData(source.Name)
						if model then
							model:SetAttribute("Parts", #model:GetDescendants())
							model.Parent = shelf
						end
					end
				end
				busy -= 1
			end)
		end
		while busy > 0 do
			task.wait()
		end
	end
	-- One flat square, for puddles and skid marks. A published place may not be allowed to make it: do without
	local ok, why = pcall(function()
		local puddle = Instance.new("Model")
		puddle.Name = "Puddle"
		local part = mesh({
			v = { -0.5, 0, -0.5, 0.5, 0, -0.5, 0.5, 0, 0.5, -0.5, 0, 0.5 },
			n = { 0, 1, 0 },
			c = {},
			u = { 0, 0, 1, 0, 1, 1, 0, 1 },
			f = { 0, 2, 1, 0, 0, 0, 0, 0, 0, 0, 2, 1, 0, 3, 2, 0, 0, 0, 0, 0, 0, 0, 3, 2 },
		}, false, false, "Puddle_1")
		part.Anchored, part.Parent = true, puddle
		puddle:SetAttribute("Parts", 1)
		puddle.Parent = shelf
	end)
	if not ok then
		warn("no puddles: " .. tostring(why))
	end
	shelf:SetAttribute("Ready", true)
end

function Models.ready(): boolean
	local shelf = ReplicatedStorage:FindFirstChild("Models")
	return shelf ~= nil and shelf:GetAttribute("Ready") == true
end
-- For the server: is there such a model? Knows at once from the data, else waits until all are out
function Models.has(name: string): boolean
	local data = ServerStorage:FindFirstChild("ModelData")
	if data then
		return data:FindFirstChild(name) ~= nil
	end
	while not Models.ready() do
		task.wait(0.2)
	end
	return (ReplicatedStorage :: any).Models:FindFirstChild(name) ~= nil
end

-- The model to clone, or nil if there is none. Waits until the server has put them all out.
function Models.get(name: string): Model?
	if not PLAYING then
		names[name] = names[name] or fromData(name) :: any
		return names[name]
	end
	local shelf = ReplicatedStorage:WaitForChild("Models")
	local found = shelf:FindFirstChild(name)
	while not found and not shelf:GetAttribute("Ready") do
		task.wait(0.1)
		found = shelf:FindFirstChild(name)
	end
	-- Parts arrive one by one
	while found and not SERVER and #found:GetDescendants() < (found:GetAttribute("Parts") or 0) do
		task.wait(0.1)
	end
	if found and not SERVER then
		Models.dress(found)
	end
	return found :: Model?
end

-- Pictures made here have no smaller copies of their own, so boards and bricks far off shimmer in waves. far: 0 near,
-- 1 across the street, 2 beyond
function Models.far(part: BasePart, far: number)
	local name = part:GetAttribute("Skin")
	local old = part:FindFirstChildOfClass("SurfaceAppearance")
	local surface = name and old and not GLOWING[name] and skin(name, 0, far)
	if surface and old and old.Parent == part then
		local s = surface:Clone()
		s.Color, s.AlphaMode = old.Color, old.AlphaMode
		s.Parent = part
		old:Destroy()
	end
end

-- Is it a road part that gets wet and snowed on?
function Models.weathers(part: Instance): boolean
	local name = part:GetAttribute("Skin") :: string?
	return name == "asphalt" or name == "gravel" or name ~= nil and LAID[name] == true
end
-- Put the weather on a road part: wet and snow are 0 to 1
function Models.wet(part: BasePart, wet: number, snow: number)
	local name = part:GetAttribute("Skin")
	if part:GetAttribute("Tracks") then
		return -- Models.tracks looks after it for now
	end
	-- Stones have no wet pictures: they darken, whiten, and are gone once snow lies thick
	if name == "gravel" then
		local bare = part:GetAttribute("Bare") or part.Color
		part:SetAttribute("Bare", bare)
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		if snow > 0.55 then
			if surface then
				surface:Destroy()
			end
			part.Material, part.Color = Enum.Material.Snow, Color3.fromRGB(214, 218, 224)
			return
		end
		if not surface then
			local dry = skin(name)
			if not dry then
				return
			end
			surface = dry:Clone()
			surface.Parent = part
		end
		part.Color = bare
		surface.Color = bare:Lerp(Color3.new(), 0.3 * wet):Lerp(Color3.new(1, 1, 1), 1.4 * snow)
		return
	end
	local surface = name and (skin(name, wet) or skin(name)) -- without leave to make pictures it only darkens
	if not surface then
		return
	end
	local old = part:FindFirstChildOfClass("SurfaceAppearance")
	local s = surface:Clone()
	s.AlphaMode = if LAID[name] then Enum.AlphaMode.Transparency else s.AlphaMode
	-- Water darkens tarmac by about half; ploughed snow leaves it grey-white
	s.Color = part.Color:Lerp(Color3.new(), 0.5 * wet):Lerp(Color3.new(1, 1, 1), 0.75 * snow)
	if LAID[name] then
		s.Color = part.Color:Lerp(Color3.new(), 0.35 * wet)
		part.Transparency = 0.9 * snow -- snow covers cracks and tracks
	end
	s.Parent = part
	if old then
		old:Destroy()
	end
end

-- How dirty a car is, 0 to 1
function Models.soil(car: Instance, dirt: number)
	for _, part in car:GetDescendants() do
		if part.Name == "Grime" and part:IsA("BasePart") then
			-- The first of it shows soon, the last bit slowly
			local clean = 1 - math.clamp(dirt, 0, 1) ^ 0.7
			part:SetAttribute("Soil", clean)
			if part:FindFirstChildOfClass("SurfaceAppearance") then -- without its picture it is a brown band
				part.Transparency = clean
			end
		end
	end
end

-- Traffic dries two strips in each lane first, and keeps them clear of snow. Put that on a lane's wear, or take it off
local TAR, BARE, SLUSH =
	Color3.fromRGB(150, 148, 146), Color3.fromRGB(92, 94, 98), Color3.fromRGB(176, 180, 186)
function Models.tracks(part: BasePart, wet: number, snow: number, rain: number, snowing: number)
	if part:GetAttribute("Skin") ~= "wear" then
		return
	end
	local mode, much, colour = "", 0, TAR
	if snow > 0.06 then
		mode, much = "tracks0.33", math.clamp(snow * 4, 0, 1) * (1 - 0.4 * snowing * snow)
		colour = BARE:Lerp(SLUSH, 0.45 * snowing)
	elseif rain < 0.08 and wet > 0.1 then
		mode, much = "tracks0", math.clamp((wet - math.max(0, 1.7 * wet - 0.7)) * 2.6, 0, 0.9)
	end
	if mode == "" then
		if part:GetAttribute("Tracks") then
			part:SetAttribute("Tracks", nil)
			Models.wet(part, math.round(wet * 3) / 3, math.round(snow * 8) / 8)
		end
		return
	end
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if part:GetAttribute("Tracks") ~= mode or not surface then
		local new = skin("tracks", if snow > 0.06 then 1 / 3 else 0) or skin("tracks")
		if not new then
			return
		end
		local old = surface
		surface = new:Clone()
		surface.AlphaMode = Enum.AlphaMode.Transparency
		surface.Parent = part
		part:SetAttribute("Tracks", mode)
		if old then
			old:Destroy()
		end
	end
	surface.Color, part.Transparency = colour, 1 - much
end

-- For tools/upload.luau: one model from its data, and one surface picture ready to send
function Models.make(name: string): Model?
	return fromData(name)
end
function Models.image(key: string): EditableImage?
	local plain = tonumber(string.match(key, "^plain_(%d+)$"))
	local content = if plain then flat(plain) else map(key, 0)
	return content and content.Object :: EditableImage?
end

-- One of our pictures on a flat square, a stud wide until it is resized. Waits for the picture
function Models.flat(name: string): BasePart?
	local shelf = ReplicatedStorage:FindFirstChild("Models")
	local source = shelf and shelf:FindFirstChild("Puddle")
	local square = source and source:FindFirstChildWhichIsA("BasePart")
	if not square then
		return nil
	end
	local part = square:Clone()
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow =
		true, false, false, false, false
	part.Color, part.Transparency = Color3.new(1, 1, 1), 0
	part:SetAttribute("Skin", name)
	dress(part)
	return if part:FindFirstChildOfClass("SurfaceAppearance") then part else nil
end

function Models.dress(model: Instance)
	if model:IsA("BasePart") then
		dress(model)
	end
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			dress(part)
		end
	end
end

-- Make the surfaces on this model anew instead of using copies
function Models.fresh(model: Instance)
	local made: { [string]: SurfaceAppearance } = {}
	for _, part in model:GetDescendants() do
		local name = part:GetAttribute("Skin")
		local old = name and part:FindFirstChildOfClass("SurfaceAppearance")
		if old then
			made[name] = made[name] or create(name, 0) :: SurfaceAppearance
			local s = made[name]:Clone()
			s.Color, s.AlphaMode = old.Color, old.AlphaMode
			s.EmissiveStrength, s.EmissiveTint = old.EmissiveStrength, old.EmissiveTint
			s.Parent = part
			old:Destroy()
		end
	end
end

-- For tests: what each surface picture holds, and one made afresh
function Models.look(id: string): string
	local content = maps[id]
	local image = content and content.Object :: EditableImage?
	if not image then
		return id .. " missing"
	end
	local b = image:ReadPixelsBuffer(Vector2.zero, Vector2.new(4, 4))
	return ("%s %d px %d %d %d %d"):format(
		id,
		image.Size.X,
		buffer.readu8(b, 0),
		buffer.readu8(b, 1),
		buffer.readu8(b, 2),
		buffer.readu8(b, 3)
	)
end

return Models
