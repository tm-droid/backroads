--!strict
-- Street lamps that come on at dusk, and traffic lights. Only the lamps near the camera throw real light.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Signals = require(Shared.County.Signals)
local Look = require(Shared.Look)
local Sky = require(Shared.Sky)

local Lamps = {}
local rgb = Color3.fromRGB
local WARM = rgb(255, 196, 120) -- the orange of old sodium lamps
local SIGNAL = {
	Red = { rgb(255, 44, 34), rgb(84, 20, 18) },
	Yellow = { rgb(255, 190, 40), rgb(88, 66, 18) },
	Green = { rgb(60, 255, 150), rgb(18, 70, 44) },
}
local LIGHTS = 14
local street: { [BasePart]: boolean } = {}
local signal: { [BasePart]: string } = {}
local glows: { [BasePart]: boolean } = {} -- windows, porch lamps and lit signs, and whether each is on now
local lights: { { light: PointLight, on: BasePart? } } = {}
local lit, since = false, 1

local function show(part: BasePart, on: boolean)
	part.Material = if on then Enum.Material.Neon else Enum.Material.Glass
	part.Color = if on then WARM else rgb(236, 226, 196)
end

-- Homes go to bed one by one and wake one by one; shops leave a lamp on in the window all night
local function glow(part: BasePart)
	local late = part:GetAttribute("Late") or -1
	local hour = workspace:GetAttribute("Clock") or 12
	local on = lit
		and (
			late < 0
			or hour > 12 and hour < 21.2 + 3 * late
			or hour < 9 and hour > 5.2 + 1.6 * late
		)
	if glows[part] == on then
		return
	end
	local look = Look[part.Name]
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if part:GetAttribute("Skin") and not surface then
		return -- not dressed yet
	end
	glows[part] = on
	if surface then
		surface.EmissiveStrength = if on then 1.1 else 0
		surface.EmissiveTint = rgb(255, 214, 150)
	elseif look and look.glow then
		part.Material = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic
		part.Color = if on then look.glow:Lerp(Color3.new(), 0.25) else look.colour
	end
end

local function watch(tag: string, add: (BasePart) -> (), remove: (BasePart) -> ())
	for _, p in CollectionService:GetTagged(tag) do
		add(p :: BasePart)
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(add :: any)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(remove :: any)
end

function Lamps.start()
	watch("StreetLamp", function(p)
		street[p] = true
		show(p, lit)
	end, function(p)
		street[p] = nil
	end)
	watch("Signal", function(p)
		signal[p] = ""
	end, function(p)
		signal[p] = nil
	end)
	watch("Glow", function(p)
		glows[p] = false
		glow(p)
	end, function(p)
		glows[p] = nil
	end)
	for _ = 1, LIGHTS do
		local light = Instance.new("PointLight")
		light.Range, light.Brightness, light.Color, light.Shadows = 46, 1.5, WARM, false
		table.insert(lights, { light = light })
	end
end

function Lamps.step(dt: number)
	since += dt
	if since < 0.2 then
		return
	end
	since = 0
	local function read(name: string): number
		return workspace:GetAttribute(name) or 0
	end
	local dark = Sky.dark(workspace:GetAttribute("Clock") or 12, {
		cloud = read("Cloud"),
		rain = read("Rain"),
		snow = read("Snowing"),
		fog = read("Fog"),
	})
	local on = dark > (if lit then 0.24 else 0.3)
	if on ~= lit then
		lit = on
		for p in street do
			show(p, on)
		end
	end
	for p in glows do
		glow(p)
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	local near = {}
	if on then
		for p in street do
			local far = (p.Position - eye).Magnitude
			if far < 500 then
				table.insert(near, { part = p, far = far })
			end
		end
		table.sort(near, function(a, b)
			return a.far < b.far
		end)
	end
	-- Leave lights where they are if their lamp is still among the nearest
	local wanted: { [BasePart]: boolean } = {}
	for i = 1, math.min(LIGHTS, #near) do
		wanted[near[i].part] = true
	end
	for _, l in lights do
		if l.on and wanted[l.on] then
			wanted[l.on] = nil
		else
			l.on, l.light.Parent = nil, nil
		end
	end
	for _, l in lights do
		local p = if l.on then nil else next(wanted)
		if p then
			wanted[p] = nil
			l.on, l.light.Parent = p, p
		end
	end
	local now = workspace:GetServerTimeNow()
	local major, minor = Signals.state(now, true), Signals.state(now, false)
	for p, was in signal do
		local shows = if p:GetAttribute("Major") then major else minor
		if shows ~= was then
			signal[p] = shows
			local own = shows == p.Name
			p.Material = if own then Enum.Material.Neon else Enum.Material.Glass
			p.Color = SIGNAL[p.Name][if own then 1 else 2]
		end
	end
end

return Lamps
