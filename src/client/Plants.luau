--!strict
--[[
Trees and bushes, on the player's own screen only. The county is cut into squares. Squares near the camera get
whole trees, squares further off get flat pictures of them, and the rest get nothing. Parts are used again rather
than made anew, and only a little is done each frame.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Models = require(Shared.Models)
local Terrain = require(Shared.County.Terrain)
local Wind = require(script.Parent.Wind)

local Plants = {}
Plants.near = 300 -- studs: whole trees
Plants.far = 1500 -- studs: pictures of trees
Plants.small = 420 -- bushes stop here
Plants.sway = 130 -- studs: these move in the wind
local CELL = 125
local WORK = 0.0016 -- seconds a frame
local SINK = 0.35
local FOOT = 2 -- studs the roots spread, on a tree of the size it was drawn

type Plant = {
	kind: string,
	model: string,
	x: number,
	y: number,
	z: number,
	tall: number,
	turn: number,
	tint: number,
	lower: number?,
}
type Cell = {
	x: number,
	z: number,
	plants: { Plant },
	level: number,
	want: number,
	parts: { BasePart },
	rests: { CFrame }, -- where each part stands in still air
	owners: { Plant }, -- and whose it is
}
type Piece = { part: BasePart, rest: CFrame, size: Vector3, name: string }
local WHITE = Color3.fromRGB(240, 244, 250)
local snowy = 0 -- how white they stand now, in four steps
type Kind = {
	models: { string },
	tall: { number },
	tints: { { Color3 | number } },
	small: boolean?,
	evergreen: boolean?,
}

local rgb = Color3.fromRGB
-- Early October in the hills. Each tint: colour, how common
local KINDS: { [string]: Kind } = {
	sugar_maple = {
		models = { "Maple", "MapleTall" },
		tall = { 13.5, 16.4 },
		tints = {
			{ rgb(118, 126, 56), 0.34 },
			{ rgb(206, 150, 54), 0.22 },
			{ rgb(204, 106, 42), 0.24 },
			{ rgb(164, 58, 40), 0.12 },
			{ rgb(150, 138, 58), 0.08 },
		},
	},
	oak = {
		models = { "Oak" },
		tall = { 15 },
		tints = {
			{ rgb(112, 112, 54), 0.5 },
			{ rgb(146, 104, 54), 0.3 },
			{ rgb(138, 72, 46), 0.2 },
		},
	},
	hemlock = {
		evergreen = true,
		models = { "Hemlock" },
		tall = { 16.9 },
		tints = { { rgb(72, 92, 58), 1 } },
	},
	pine = {
		evergreen = true,
		models = { "Pine" },
		tall = { 19.8 },
		tints = { { rgb(92, 112, 70), 1 } },
	},
	red_cedar = {
		evergreen = true,
		models = { "Cedar" },
		tall = { 8.2 },
		tints = { { rgb(84, 92, 58), 1 } },
	},
	bush = {
		models = { "Bush" },
		tall = { 2.1 },
		small = true,
		tints = {
			{ rgb(106, 112, 56), 0.5 },
			{ rgb(150, 116, 56), 0.3 },
			{ rgb(150, 66, 44), 0.2 },
		},
	},
	hedge = {
		models = { "Hedge" },
		tall = { 2.4 },
		small = true,
		tints = { { rgb(96, 108, 54), 0.7 }, { rgb(136, 112, 58), 0.3 } },
	},
	sumac = {
		models = { "Sumac" },
		tall = { 2.9 },
		small = true,
		tints = { { rgb(182, 54, 36), 0.7 }, { rgb(200, 104, 44), 0.3 } },
	},
	goldenrod = {
		models = { "Goldenrod" },
		tall = { 1.2 },
		small = true,
		tints = { { rgb(255, 255, 255), 1 } },
	},
}

local pieces: { [string]: { Piece } } = {}
local cells: { [number]: Cell } = {}
local spare: { [string]: { BasePart } } = {}
local queue: { Cell } = {}
local folder: Folder
local STUD = 0.28
local AWAY = CFrame.new(0, -5000, 0)

local function key(x: number, z: number): number
	return (x + 500) * 1000 + z + 500
end

-- One part for each piece, tint and use; taken from those put away if there are any
local function part(p: Piece, tint: Color3, code: string): BasePart
	local shelf = spare[code]
	local found = shelf and table.remove(shelf)
	if found then
		return found
	end
	local new = p.part:Clone()
	local surface = new:FindFirstChildOfClass("SurfaceAppearance")
	-- Only leaves turn; bark keeps its own colour
	if surface and string.sub(p.part.Name, 1, 4) == "Leaf" then
		surface.Color, new.Color = tint, tint
	end
	new:SetAttribute("Code", code)
	new.Parent = folder
	return new
end

local function clear(cell: Cell)
	for _, p in cell.parts do
		local code = p:GetAttribute("Code") :: string
		if string.match(code, "%d+$") ~= tostring(snowy) then
			p:Destroy() -- it wears the colour of an earlier snow
			continue
		end
		spare[code] = spare[code] or {}
		table.insert(spare[code], p)
		p.CFrame = AWAY
	end
	table.clear(cell.parts)
	table.clear(cell.rests)
	table.clear(cell.owners)
end

-- On a slope a trunk stands deeper, or its downhill side would hang in the air
local ground: any = nil
local function lower(t: Plant): number
	if t.lower then
		return t.lower
	end
	ground = ground or County.load().model
	local foot = t.tall * FOOT
	local drop = 0
	for i = 0, 3 do
		local a = i * math.pi / 2
		local y = Terrain.height(ground, t.x + math.cos(a) * foot, t.z + math.sin(a) * foot)
		drop = math.max(drop, t.y - y)
	end
	t.lower = math.clamp(drop, 0, 3)
	return t.lower :: number
end

local function fill(cell: Cell)
	local level = cell.want
	clear(cell)
	cell.level = level
	if level == 0 then
		return
	end
	for _, t in cell.plants do
		local kind = KINDS[t.kind]
		if kind.small and level == 1 then
			continue
		end
		local name = if level >= 2 then t.model else t.model .. "Far"
		local scale = t.tall
		local at = CFrame.new(t.x, t.y - SINK - lower(t), t.z) * CFrame.Angles(0, t.turn, 0)
		for i, p in pieces[name] or {} do
			-- Snow lies on low things and evergreens; from bare-topped trees most of it falls through
			local tint = Plants.colour(t)
			local new = part(p, tint, name .. i .. "." .. t.tint .. "." .. snowy)
			new.Size = p.size * scale
			local rest = at * (p.rest.Rotation + p.rest.Position * scale)
			new.CFrame = rest
			table.insert(cell.parts, new)
			table.insert(cell.rests, rest)
			table.insert(cell.owners, t)
		end
	end
end

local since, at = 9, Vector3.zero
local function plan(eye: Vector3)
	local reach = math.ceil(Plants.far / CELL)
	local cx, cz = eye.X // CELL, eye.Z // CELL
	for _, cell in cells do
		if cell.level > 0 or cell.want > 0 then
			cell.want = 0
		end
	end
	for x = cx - reach, cx + reach do
		for z = cz - reach, cz + reach do
			local cell = cells[key(x, z)]
			if cell then
				-- To the nearest edge of the square, not its middle
				local dx = math.max(0, math.abs(cell.x - eye.X) - CELL / 2)
				local dz = math.max(0, math.abs(cell.z - eye.Z) - CELL / 2)
				local far = math.sqrt(dx * dx + dz * dz)
				-- A little slack, so that a square on the line does not swap to and fro
				local near = Plants.near + (if cell.level == 2 then 40 else 0)
				cell.want = if far < near then 2 elseif far < Plants.far then 1 else 0
			end
		end
	end
	table.clear(queue)
	for _, cell in cells do
		if cell.want ~= cell.level then
			table.insert(queue, cell)
		end
	end
	local function rank(c: Cell): number
		return (c.x - eye.X) ^ 2 + (c.z - eye.Z) ^ 2
	end
	table.sort(queue, function(a, b)
		return rank(a) > rank(b)
	end)
end

-- Lean what stands near in the wind, thirty times a second
local moving, places = {} :: { BasePart }, {} :: { CFrame }
local rested = 0
local function sway(eye: Vector3, dt: number)
	rested += dt
	if rested < 1 / 32 then
		return
	end
	rested = 0
	table.clear(moving)
	table.clear(places)
	local now, reach = workspace:GetServerTimeNow() % 86400, Plants.sway
	for x = (eye.X - reach) // CELL, (eye.X + reach) // CELL do
		for z = (eye.Z - reach) // CELL, (eye.Z + reach) // CELL do
			local cell = cells[key(x, z)]
			if not cell or cell.level < 2 then
				continue
			end
			local last: Plant?, turn = nil, CFrame.identity
			for i, p in cell.parts do
				local t = cell.owners[i]
				if t ~= last then
					last = t
					-- Fading out with distance, so that nothing stops with a jerk
					local far = math.sqrt((t.x - eye.X) ^ 2 + (t.z - eye.Z) ^ 2)
					local much = math.clamp((reach - far) / 40, 0, 1)
					if much > 0 then
						local foot = CFrame.new(t.x, t.y - SINK - lower(t), t.z)
						local tall = pieces[t.model][1].size.Y * t.tall
						turn = foot * Wind.lean(t.x, t.z, tall, now, much) * foot:Inverse()
					else
						last = nil
						continue
					end
				end
				table.insert(moving, p)
				table.insert(places, turn * cell.rests[i])
			end
		end
	end
	if #moving > 0 then
		workspace:BulkMoveTo(moving, places, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

function Plants.step(dt: number)
	since += dt
	local eye = workspace.CurrentCamera.CFrame.Position
	if since > 0.5 or (eye - at).Magnitude > 60 then
		since, at = 0, eye
		local snow = math.round((workspace:GetAttribute("Snow") or 0) * 4)
		if snow ~= snowy then
			snowy = snow
			for _, cell in cells do
				if cell.level > 0 then
					cell.level = -1 -- to be put up again in the new colour, a few each frame
				end
			end
			-- Those put away wear a colour that will not be asked for again soon
			for code, shelf in spare do
				for _, p in shelf do
					p:Destroy()
				end
				spare[code] = nil
			end
		end
		plan(eye)
	end
	local began = os.clock()
	while #queue > 0 and os.clock() - began < WORK do
		fill(table.remove(queue) :: Cell)
	end
	sway(eye, dt)
end

-- The trees round a point, nearest first, for the mirrors
function Plants.around(eye: Vector3, reach: number, most: number): { Plant }
	local found = {}
	for x = (eye.X - reach) // CELL, (eye.X + reach) // CELL do
		for z = (eye.Z - reach) // CELL, (eye.Z + reach) // CELL do
			local cell = cells[key(x, z)]
			for _, t in if cell then cell.plants else {} do
				if
					not KINDS[t.kind].small
					and (t.x - eye.X) ^ 2 + (t.z - eye.Z) ^ 2 < reach * reach
				then
					table.insert(found, t)
				end
			end
		end
	end
	table.sort(found, function(a, b)
		return (a.x - eye.X) ^ 2 + (a.z - eye.Z) ^ 2 < (b.x - eye.X) ^ 2 + (b.z - eye.Z) ^ 2
	end)
	for i = #found, most + 1, -1 do
		found[i] = nil
	end
	return found
end
-- The flat picture of one plant, and a name for it that tells its colour too
function Plants.picture(t: Plant): (string, { Piece }?)
	return t.model .. t.tint .. "." .. snowy, pieces[t.model .. "Far"]
end
function Plants.colour(t: Plant): Color3
	local kind = KINDS[t.kind]
	local most = if kind.small then 0.8 elseif kind.evergreen then 0.6 else 0.42
	return (kind.tints[t.tint][1] :: Color3):Lerp(WHITE, most * snowy / 4)
end

function Plants.report(): string
	local count, used = 0, { 0, 0 }
	for _, c in cells do
		count += #c.parts
		if c.level > 0 then
			used[c.level] += 1
		end
	end
	local kept = 0
	for _, s in spare do
		kept += #s
	end
	return `{count} parts up, {kept} kept, whole squares {used[2]}, picture squares {used[1]}, waiting {#queue}`
end

function Plants.start()
	folder = Instance.new("Folder")
	folder.Name = "Plants"
	folder.Parent = workspace
	local source = Models.get("Plants")
	if not source then
		return
	end
	for _, p in source:GetChildren() do
		if p:IsA("BasePart") then
			local name, pivot = p:GetAttribute("Move") :: string, p:GetAttribute("Pivot") :: Vector3
			local copy = p:Clone()
			copy.CanCollide, copy.CanQuery, copy.CanTouch, copy.Anchored = false, false, false, true
			-- Pictures cast no shadow: they would fall as thin lines
			copy.CastShadow = string.sub(name, -3) ~= "Far"
			copy:ClearAllChildren()
			Models.dress(copy)
			pieces[name] = pieces[name] or {}
			table.insert(
				pieces[name],
				{ part = copy, rest = CFrame.new(-pivot) * p.CFrame, size = p.Size, name = name }
			)
		end
	end
	local block, names = (ReplicatedStorage:WaitForChild("Growth") :: RemoteFunction):InvokeServer()
	for i = 0, buffer.len(block) // 9 - 1 do
		local o = i * 9
		local kind = names[buffer.readu8(block, o)]
		local k = KINDS[kind]
		local x, z = buffer.readi16(block, o + 1) / 4, buffer.readi16(block, o + 3) / 4
		local dice = Random.new(i * 7919 + 13)
		local which = dice:NextInteger(1, #k.models)
		local roll, tint = dice:NextNumber(), #k.tints
		for n, t in k.tints do
			roll -= t[2] :: number
			if roll <= 0 then
				tint = n
				break
			end
		end
		local cx, cz = x // CELL, z // CELL
		local id = key(cx, cz)
		if not cells[id] then
			cells[id] = {
				x = (cx + 0.5) * CELL,
				z = (cz + 0.5) * CELL,
				plants = {},
				level = 0,
				want = 0,
				parts = {},
				rests = {},
				owners = {},
			}
		end
		table.insert(cells[id].plants, {
			kind = kind,
			model = k.models[which],
			x = x,
			y = buffer.readu16(block, o + 5) / 50,
			z = z,
			tall = buffer.readu8(block, o + 7) / 2 * STUD / k.tall[which],
			turn = buffer.readu8(block, o + 8) / 255 * 2 * math.pi,
			tint = tint,
		})
		if i % 2000 == 1999 then
			task.wait()
		end
	end
	since = 9
end

return Plants
