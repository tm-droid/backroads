--!strict
--[[
What the mirrors show. The game can't draw the world twice, so each mirror has a small scene of its own: the road
behind, trees, buildings, sky and other cars. That scene is built the wrong way round (east for west), which turns
the picture left to right as a real mirror does.
]]
local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local County = require(Shared.County)
local Models = require(Shared.Models)
local Roads = require(Shared.County.Roads)
local Sky = require(Shared.Sky)
local Driver = require(script.Parent.Driver)
local Plants = require(script.Parent.Plants)
local Tow = require(script.Parent.Tow)
local Traffic = require(script.Parent.Traffic)
local View = require(script.Parent.View)
local Visuals = require(script.Parent.Visuals)

local Mirrors = {}
Mirrors.every = 1 -- frames from one mirror to the next
local rgb, V = Color3.fromRGB, Vector3.new
local STUD = 0.28
local TAR = rgb(122, 124, 127)
-- Behind the car, where the pieces of road begin and end
local BACK = { -14, 8, 26, 48, 74, 106, 144, 190, 246, 320, 420, 560, 740 }
local TREES, HOUSES, CARS, STREET, HILLS = 44, 6, 5, 10, 7
local FACES = 7 -- the largest parts of a house; the rest is too small to see in a mirror

type Glass = {
	part: Part,
	rest: CFrame,
	move: string,
	side: number,
	view: ViewportFrame,
	camera: Camera,
	sky: UIGradient,
	veil: Frame,
	road: { { tar: Part, grass: Part, left: Part, right: Part, middle: Part, bare: Color3 } },
	trees: { { code: string, parts: { BasePart } } },
	houses: { [Instance]: { BasePart } },
	hills: { Part },
	cars: { { kind: string, model: Model?, lamps: { BasePart } } },
	street: { { bulb: Part, pool: Part } }, -- lamps behind us and the light they throw on the road
	built: Vector3,
	faced: Vector3,
	dusk: boolean?, -- lamps were last drawn lit, or not; nil to draw them again
	snow: number?,
}
local glasses: { Glass } = {}
local was: Visuals.Car? = nil
local turn, beat = 0, 0
local data: any = nil

-- The same place in a world turned left to right
local function flip(cf: CFrame): CFrame
	local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return CFrame.new(-x, y, z, a, -b, -c, -d, e, f, -g, h, i)
end

local function block(parent: Instance, colour: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Material, p.Color, p.Anchored = Enum.Material.SmoothPlastic, colour, true
	p.Shape = shape or Enum.PartType.Block
	p.CFrame = CFrame.new(0, -9000, 0)
	p.Parent = parent
	return p
end

local function frame(
	parent: Instance,
	x: number,
	y: number,
	w: number,
	h: number,
	colour: Color3,
	round: number
): Frame
	local f = Instance.new("Frame")
	f.Position, f.Size = UDim2.fromScale(x, y), UDim2.fromScale(w, h)
	f.BackgroundColor3, f.BorderSizePixel = colour, 0
	if round > 0 then
		local c = Instance.new("UICorner")
		c.CornerRadius, c.Parent = UDim.new(round, 0), f
	end
	f.Parent = parent
	return f
end

local function make(m: any, gui: Instance): Glass
	local at, n = V(m.at[1], m.at[2], m.at[3]), V(m.n[1], m.n[2], m.n[3])
	local part = Instance.new("Part")
	part.Name = "MirrorGlass"
	part.Size = V(m.w, m.h, 0.01)
	part.Transparency, part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow =
		1, true, false, false, false, false
	part.Parent = workspace.CurrentCamera
	local screen = Instance.new("SurfaceGui")
	screen.Face, screen.SizingMode = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.FixedSize
	local wide = if m.side == 0 then 640 else 420
	screen.CanvasSize = Vector2.new(wide, math.round(wide * m.h / m.w))
	screen.LightInfluence, screen.Adornee, screen.ClipsDescendants = 0, part, true
	screen.ZIndexBehavior = Enum.ZIndexBehavior.Sibling -- or the haze would cover our own pillars
	screen.Parent = gui
	local back = frame(screen, 0, 0, 1, 1, rgb(255, 255, 255), if m.side == 0 then 0.32 else 0.1)
	back.ClipsDescendants = true
	local sky = Instance.new("UIGradient")
	sky.Rotation, sky.Parent = 90, back
	local view = Instance.new("ViewportFrame")
	view.Size, view.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	view.Parent = back
	local corner = Instance.new("UICorner")
	corner.CornerRadius, corner.Parent = UDim.new(if m.side == 0 then 0.32 else 0.1, 0), view
	-- Fog, falling snow and rain between us and what is behind: thick at the horizon, thin over the road close by
	local veil = frame(back, 0, 0, 1, 1, rgb(160, 170, 178), if m.side == 0 then 0.32 else 0.1)
	veil.BackgroundTransparency, veil.ZIndex = 1, 2
	local thin = Instance.new("UIGradient")
	thin.Rotation, thin.Parent = 90, veil
	thin.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 0.75),
	})
	local camera = Instance.new("Camera")
	-- Door mirrors take in a wider view than their size, as curved ones do
	local across = math.rad(if m.side == 0 then 27 elseif m.side < 0 then 24 else 32)
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(across / 2) * m.h / m.w))
	camera.Parent = view
	view.CurrentCamera = camera
	if m.side == 0 then
		-- The cabin behind the driver: roof, pillars, parcel shelf and the two rear head rests
		local dark = rgb(17, 17, 19)
		frame(screen, 0, 0, 1, 0.13, dark, 0)
		frame(screen, 0, 0.83, 1, 0.17, dark, 0)
		for _, x in { -0.10, 0.95 } do
			local pillar = frame(screen, x, -0.2, 0.15, 1.5, dark, 0)
			pillar.Rotation = if x < 0 then 16 else -16
		end
		for _, x in { 0.20, 0.66 } do
			frame(screen, x, 0.66, 0.14, 0.5, rgb(23, 23, 26), 0.25)
		end
	else
		-- A sliver of our own flank at the inner edge
		local paint =
			frame(screen, if m.side < 0 then 0.93 else -0.04, 0.35, 0.11, 0.8, rgb(90, 20, 26), 0)
		paint.Name = "Flank"
	end
	local glass: Glass = {
		part = part,
		rest = CFrame.lookAlong(at, n),
		move = m.part,
		side = m.side,
		view = view,
		camera = camera,
		sky = sky,
		veil = veil,
		road = {},
		trees = {},
		houses = {},
		hills = {},
		cars = {},
		street = {},
		built = V(1e6, 0, 0),
		faced = Vector3.zero,
	}
	for _ = 1, #BACK - 1 do
		table.insert(glass.road, {
			grass = block(view, rgb(78, 92, 54)),
			tar = block(view, TAR),
			left = block(view, rgb(214, 214, 208)),
			right = block(view, rgb(214, 214, 208)),
			middle = block(view, rgb(206, 158, 46)),
			bare = TAR,
		})
	end
	for _ = 1, TREES do
		table.insert(glass.trees, { code = "", parts = {} })
	end
	for i = 1, HILLS do
		local shade = 0.1 * (i % 3)
		table.insert(
			glass.hills,
			block(view, rgb(104, 116, 112):Lerp(rgb(136, 118, 104), shade), Enum.PartType.Ball)
		)
	end
	for _ = 1, STREET do
		local bulb = block(view, rgb(255, 214, 150), Enum.PartType.Ball)
		bulb.Material = Enum.Material.Neon
		local pool = block(view, rgb(120, 92, 58), Enum.PartType.Cylinder)
		pool.Material, pool.Transparency = Enum.Material.Neon, 0.72
		table.insert(glass.street, { bulb = bulb, pool = pool })
	end
	for _ = 1, CARS do
		table.insert(glass.cars, { kind = "", model = nil, lamps = {} })
	end
	return glass
end

local FAR = CFrame.new(0, -9000, 0)
-- Copies of the real buildings behind the car, only their largest parts
local function houses(g: Glass, middle: Vector3)
	local town = workspace:FindFirstChild("Town")
	local near = {}
	for _, m in if town then town:GetChildren() else {} do
		local far = ((m :: Model):GetPivot().Position - middle).Magnitude
		if far < 330 then
			table.insert(near, { m = m :: Model, far = far })
		end
	end
	table.sort(near, function(x, y)
		return x.far < y.far
	end)
	local keep: { [Instance]: boolean } = {}
	for i = 1, math.min(HOUSES, #near) do
		keep[near[i].m] = true
	end
	for m, parts in g.houses do
		if not keep[m] then
			for _, p in parts do
				p:Destroy()
			end
			g.houses[m] = nil
		end
	end
	for m in keep do
		if g.houses[m] then
			continue
		end
		local list: { { part: BasePart, size: number } } = {}
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") and p.Transparency < 0.9 then
				table.insert(list, { part = p, size = p.Size.Magnitude })
			end
		end
		if #list == 0 then
			continue -- not streamed in yet
		end
		table.sort(list, function(x, y)
			return x.size > y.size
		end)
		local pivot, made = (m :: Model):GetPivot(), {}
		for i = 1, math.min(FACES, #list) do
			local p = list[i].part
			local copy = p:Clone()
			copy:ClearAllChildren()
			local surface = p:FindFirstChildOfClass("SurfaceAppearance")
			if surface then
				surface:Clone().Parent = copy
			end
			for _, tag in copy:GetTags() do
				copy:RemoveTag(tag)
			end
			if copy.Material == Enum.Material.Glass then
				copy.Material, copy.Reflectance, copy.Color, copy.Transparency =
					Enum.Material.SmoothPlastic, 0, rgb(44, 52, 58), 0
			end
			-- The house is turned as a whole, or its parts would no longer fit each other
			copy.CFrame = flip(pivot) * pivot:ToObjectSpace(p.CFrame)
			copy.Parent = g.view
			table.insert(made, copy)
		end
		g.houses[m] = made
	end
end
-- Put the still things in place. Only needed once the car has moved on a little
local function settle(g: Glass, base: CFrame)
	local here, look = base.Position, base.LookVector
	g.built, g.faced = here, look
	local best, road, s, way = 90, nil :: any, 0, 1
	for _, hit in Roads.near(data.model.index, here.X, here.Z) do
		if not hit.road.drive and hit.d < best and math.abs(hit.o) < 60 then
			best, road, s = hit.d, hit.road, hit.s
		end
	end
	if road then
		local _, _, hx, hz = Roads.at(road, s)
		way = if hx * look.X + hz * look.Z >= 0 then 1 else -1
	end
	local function point(back: number): (Vector3?, number, number, number)
		local at = s - way * back
		if not road or at < 0 or at > road.len then
			return nil, 0, 0, 0
		end
		local x, z = Roads.point(road, at, 0)
		return V(x, Roads.surface(road, at, 0), z),
			Roads.read(road, road.pl, at),
			Roads.read(road, road.pr, at),
			Roads.read(road, road.line, at)
	end
	for i, piece in g.road do
		local a, al, ar, line = point(BACK[i])
		local b = point(BACK[i + 1])
		if a and b then
			local long = (b - a).Magnitude + 1.5
			-- Facing the way we came from, so the car's right is on the left here
			local cf = CFrame.lookAt((a + b) / 2, b)
			local wide = al + ar
			local lean = (if way > 0 then al - ar else ar - al) / 2
			local function lay(p: Part, across: number, w: number, up: number)
				p.Size = V(w, 0.2, long)
				p.CFrame = flip(cf * CFrame.new(across, up, 0))
			end
			lay(piece.grass, 0, 900, -0.75)
			lay(piece.tar, lean, wide, -0.1)
			lay(piece.left, -line, 0.45, -0.07)
			lay(piece.right, line, 0.45, -0.07)
			lay(piece.middle, 0, 0.9, -0.07)
			local at = math.clamp(s - way * BACK[i], 0, road.len)
			local gravel = (road.surface or Roads.class(road, at).surface) == "gravel"
			-- Snow buries the lines and whitens the road, as it does outside
			local snow = workspace:GetAttribute("Snow") or 0
			local show = if gravel then 1 else 0.9 * snow
			piece.bare = if gravel then rgb(142, 130, 112) else TAR
			piece.tar.Color = piece.bare:Lerp(rgb(206, 210, 216), 0.75 * snow)
			piece.left.Transparency, piece.right.Transparency = show, show
			piece.middle.Transparency = if Roads.read(road, road.med, at) > 1 then 1 else show
		else
			piece.tar.CFrame, piece.left.CFrame, piece.right.CFrame, piece.middle.CFrame =
				FAR, FAR, FAR, FAR
			if i == 1 or not a then
				local dead = CFrame.lookAlong(here - look * V(1, 0, 1) * BACK[i], look * V(1, 0, 1))
				piece.grass.Size = V(900, 0.2, BACK[i + 1] - BACK[i] + 2)
				piece.grass.CFrame = flip(dead * CFrame.new(0, -0.9, (BACK[i + 1] - BACK[i]) / 2))
			end
		end
	end
	-- Hills far behind close the view, as they do all round the county
	local flat = (look * V(1, 0, 1)).Unit
	for i, hill in g.hills do
		local across = (i - (HILLS + 1) / 2) * 330
		local tall = 95 + 45 * math.sin(i * 2.4 + here.X * 0.0007)
		hill.Size = V(620, tall * 2, 320)
		hill.CFrame = flip(
			CFrame.lookAlong(here - flat * (1150 + 60 * (i % 2)), flat)
				* CFrame.new(across, -tall * 0.42, 0)
		)
	end
	-- The same flat pictures that stand for trees far off
	local trees = Plants.around(here - look * 260, 330, TREES)
	for i, slot in g.trees do
		local t = trees[i]
		local code, list = "", nil
		if t then
			code, list = Plants.picture(t)
		end
		if slot.code ~= code then
			for _, p in slot.parts do
				p:Destroy()
			end
			slot.code, slot.parts = code, {}
			for k, p in list or {} do
				local copy = p.part:Clone()
				local surface = copy:FindFirstChildOfClass("SurfaceAppearance")
				if surface and t then
					surface.Color = Plants.colour(t)
				end
				copy.Parent = g.view
				slot.parts[k] = copy
			end
		end
		if t and list then
			local at = flip(CFrame.new(t.x, t.y - 0.35, t.z) * CFrame.Angles(0, t.turn, 0))
			for k, p in list do
				slot.parts[k].Size = p.size * t.tall
				slot.parts[k].CFrame = at * (p.rest.Rotation + p.rest.Position * t.tall)
			end
		end
	end
	houses(g, here - look * 200)
end

-- Street lamps behind the car, once they are lit
local function lampsBehind(g: Glass, base: CFrame, lit: boolean)
	local near = {}
	if lit then
		for _, p in CollectionService:GetTagged("StreetLamp") do
			local away = (p :: BasePart).Position - base.Position
			if away:Dot(base.LookVector) < 0 and away.Magnitude < 520 then
				table.insert(near, { at = (p :: BasePart).Position, far = away.Magnitude })
			end
		end
		table.sort(near, function(a, b)
			return a.far < b.far
		end)
	end
	for i, s in g.street do
		local lamp = near[i]
		if lamp then
			-- Far lamps are drawn larger than life, as glare does
			s.bulb.Size = Vector3.one * (1.1 + lamp.far * 0.004)
			s.bulb.CFrame = flip(CFrame.new(lamp.at))
			s.pool.Size = V(0.06, 34, 34)
			s.pool.CFrame = flip(CFrame.new(lamp.at.X, base.Y + 0.12, lamp.at.Z))
				* CFrame.Angles(0, 0, math.pi / 2)
		else
			s.bulb.CFrame, s.pool.CFrame = FAR, FAR
		end
	end
end

local LIGHT = { Paint = true, GlassDark = true, LampHead = true, Plain = true, PaintLower = true }
local function dressCar(slot: any, kind: string, view: ViewportFrame)
	if slot.kind == kind then
		return
	end
	if slot.model then
		slot.model:Destroy()
	end
	slot.kind, slot.model, slot.lamps = kind, nil, {}
	local template = Models.get(kind .. "Low")
	if not template then
		return
	end
	local model = Instance.new("Model")
	for _, p in template:GetDescendants() do
		if p:IsA("BasePart") and LIGHT[p.Name] then
			local copy = p:Clone()
			copy:SetAttribute("Rest", p.CFrame)
			if p.Name == "GlassDark" then
				-- The little world in the mirror has no sky to reflect: shiny glass comes out cream
				copy.Material, copy.Reflectance, copy.Color =
					Enum.Material.SmoothPlastic, 0, rgb(34, 40, 45)
			end
			copy.Parent = model
			if p.Name == "LampHead" then
				table.insert(slot.lamps, copy)
				-- What glare looks like from the front: a soft ball of light round each lamp
				for side = -1, 1, 2 do
					local ball = Instance.new("Part")
					ball.Name, ball.Shape, ball.Material =
						"Glare", Enum.PartType.Ball, Enum.Material.Neon
					ball.Color, ball.Transparency = rgb(255, 240, 206), 1
					ball:SetAttribute(
						"Rest",
						p.CFrame * CFrame.new(side * math.max(0, p.Size.X / 2 - 0.7), 0, 0)
					)
					ball.Parent = model
				end
			end
		end
	end
	model.Parent = view
	slot.model = model
end

local function others(g: Glass, mine: Visuals.Car, base: CFrame, lit: boolean)
	local list = {}
	local function consider(kind: string, at: CFrame, colour: Color3?, still: boolean?)
		local away = at.Position - base.Position
		local behind = -away:Dot(base.LookVector)
		if behind > -6 and away.Magnitude < 640 then
			table.insert(list, {
				kind = kind,
				at = at,
				colour = colour,
				far = away.Magnitude,
				still = still == true,
			})
		end
	end
	for _, c in Visuals.cars do
		if c ~= mine then
			consider(c.kind, c.root.CFrame * c.origin, c.model:GetAttribute("Colour") :: Color3?)
		end
	end
	Tow.each(function(kind, at, colour)
		consider(kind, at, colour, true) -- a dead car has no lamps on
	end)
	for _, c in Traffic.cars do
		local root = c.root
		if root then
			consider(c.kind, Traffic.base(c) :: CFrame, Traffic.colour(c))
		end
	end
	local parked = workspace:FindFirstChild("Parked")
	for _, m in if parked then parked:GetChildren() else {} do
		local at = m:GetAttribute("At") :: CFrame?
		if at and (at.Position - base.Position).Magnitude < 260 then
			consider(m.Name, at, m:GetAttribute("Colour") :: Color3?, true)
		end
	end
	table.sort(list, function(a, b)
		return a.far < b.far
	end)
	for i, slot in g.cars do
		local c = list[i]
		if c then
			dressCar(slot, c.kind, g.view)
			if slot.model then
				local on = lit and not c.still
				for _, p in slot.model:GetChildren() do
					local part = p :: BasePart
					part.CFrame = flip(c.at * (part:GetAttribute("Rest") :: CFrame))
					if part.Name == "Paint" and c.colour then
						part.Color = c.colour
					elseif part.Name == "Glare" then
						part.Transparency = if on and c.far > 45 then 0.72 else 1 -- close by you see the lamp itself
						part.Size = Vector3.one * math.clamp(c.far * 0.012, 0.6, 4.5)
					end
				end
				for _, p in slot.lamps do
					p.Material = if on then Enum.Material.Neon else Enum.Material.Glass
					p.Color = if on then rgb(255, 244, 214) else rgb(214, 216, 214)
				end
			end
		elseif slot.model then
			slot.model:Destroy()
			slot.kind, slot.model, slot.lamps = "", nil, {}
		end
	end
end

local function clear()
	for _, g in glasses do
		local gui = g.view:FindFirstAncestorOfClass("SurfaceGui")
		if gui then
			gui:Destroy()
		end
		g.part:Destroy()
	end
	table.clear(glasses)
end

function Mirrors.step()
	local car = Driver.ride
	if car ~= was then
		clear()
		was = car
	end
	if not car or not data or not car.ready then
		return
	end
	if #glasses == 0 then
		local template = Models.get(car.kind)
		local list = template and template:GetAttribute("Mirrors")
		if type(list) == "string" then
			for _, m in HttpService:JSONDecode(list) do
				table.insert(glasses, make(m, Players.LocalPlayer:WaitForChild("PlayerGui")))
			end
		end
		if #glasses == 0 then
			return
		end
	end
	local base = car.root.CFrame * car.origin
	for _, g in glasses do
		local mover = car.movers[g.move]
		g.part.CFrame = base * (if mover and mover.at then mover.at else CFrame.identity) * g.rest
	end
	if not View.inside and View.free == nil then
		return
	end
	-- One mirror each frame, fewer on a slow device
	beat += 1
	if beat % Mirrors.every ~= 0 then
		return
	end
	turn = turn % #glasses + 1
	local g = glasses[turn]
	if (g.built - base.Position).Magnitude > 12 or g.faced:Dot(base.LookVector) < 0.985 then
		settle(g, base)
		g.dusk = nil
	end
	local function read(name: string): number
		return workspace:GetAttribute(name) or 0
	end
	local weather =
		{ cloud = read("Cloud"), rain = read("Rain"), snow = read("Snowing"), fog = read("Fog") }
	local dark = Sky.dark(workspace:GetAttribute("Clock") or 12, weather)
	others(g, car, base, dark > 0.25 or weather.rain > 0.15)
	local lit = dark > 0.35
	if g.dusk ~= lit then
		g.dusk = lit
		lampsBehind(g, base, lit)
	end
	local dull = math.max(weather.cloud * 0.6, weather.rain, weather.fog)
	-- With the sun near or under the edge of the world the sky is a dull grey green, long before it is night
	local up = math.clamp(Lighting:GetSunDirection().Y * 2, 0, 1)
	local dusk = 1 - math.clamp(up / 0.35, 0, 1)
	local low = rgb(160, 194, 206)
		:Lerp(rgb(168, 174, 178), dull)
		:Lerp(rgb(114, 114, 110), dusk)
		:Lerp(rgb(20, 25, 38), dark)
	local high = rgb(84, 146, 176)
		:Lerp(rgb(142, 150, 156), dull)
		:Lerp(rgb(63, 74, 74), dusk)
		:Lerp(rgb(7, 9, 18), dark)
	g.sky.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, high),
		ColorSequenceKeypoint.new(0.45, low),
		ColorSequenceKeypoint.new(1, low),
	})
	local thick = math.max(weather.fog * 1.2, weather.snow * 0.75, weather.rain * 0.45)
	g.veil.BackgroundColor3, g.veil.BackgroundTransparency =
		low:Lerp(rgb(96, 112, 124), 0.55 * math.min(thick, 1)), 1 - math.clamp(thick, 0, 0.95)
	local day = 1 - dark * 0.86
	-- As the sun goes down the ground outside darkens and turns brown long before it is night
	local fill = day * (0.85 + 0.15 * up) * (1 + 0.45 * dusk * (1 - dark))
	g.view.Ambient =
		Color3.new((0.50 + 0.12 * up) * fill, (0.50 + 0.16 * up) * fill, (0.46 + 0.24 * up) * fill)
	g.view.LightColor = Color3.new(0.80, 0.64, 0.48)
		:Lerp(Color3.new(0.86, 0.80, 0.70), up)
		:Lerp(Color3.new(0.02, 0.025, 0.04), math.max(dark, dull * 0.6))
	local sun = -Lighting:GetSunDirection()
	g.view.LightDirection = V(-sun.X, sun.Y, sun.Z)
	local snow = math.round((workspace:GetAttribute("Snow") or 0) * 8) / 8
	if g.snow ~= snow then
		g.snow = snow
		for _, piece in g.road do
			piece.grass.Color = rgb(78, 92, 54):Lerp(rgb(226, 230, 236), 0.85 * snow)
			piece.tar.Color = piece.bare:Lerp(rgb(206, 210, 216), 0.75 * snow)
		end
	end
	local seat = Vector3.zero
	local out = if g.side == 0 then math.rad(1.5) else -g.side * math.rad(11)
	local eye = g.part.Position + seat
	local level = CFrame.lookAlong(eye, -base.LookVector, base.UpVector)
	-- Turned outwards a little, and down
	g.camera.CFrame = flip(level * CFrame.Angles(0, -out, 0) * CFrame.Angles(math.rad(-2.2), 0, 0))
	if g.side ~= 0 then
		local flank = g.view:FindFirstAncestorOfClass("SurfaceGui"):FindFirstChild("Flank") :: Frame
		local paint = car.model:GetAttribute("Colour")
		if typeof(paint) == "Color3" then
			flank.BackgroundColor3 = paint:Lerp(rgb(12, 12, 14), 0.25 + 0.65 * dark)
		end
	end
end

function Mirrors.start()
	data = County.load()
end

return Mirrors
