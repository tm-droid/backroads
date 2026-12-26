--!strict
--[[
The light for a time of day and the weather. The server moves the clock; each player's side draws it.
Values between the key times are blended. wet and snow are 0 to 1, cloud 0 to 1, fog 0 to 1.
]]
local Lighting = game:GetService("Lighting")

local Sky = {}
export type Weather = { cloud: number, rain: number, snow: number, fog: number }
Sky.CLEAR = { cloud = 0.35, rain = 0, snow = 0, fog = 0 } :: Weather

local rgb = Color3.fromRGB
-- Roblox's own newer sky, the one its starting places have: the default one is turquoise
local SIDE = "rbxassetid://6444884337"
local PICTURES = {
	SkyboxBk = SIDE,
	SkyboxFt = SIDE,
	SkyboxLf = SIDE,
	SkyboxRt = SIDE,
	SkyboxDn = "rbxassetid://6444884785",
	SkyboxUp = "rbxassetid://6412503613",
	SunTextureId = "rbxassetid://6196665106",
	MoonTextureId = "rbxassetid://6444320592",
}
type Key = {
	at: number,
	bright: number,
	exposure: number,
	inside: Color3, -- Ambient
	outside: Color3, -- OutdoorAmbient
	sun: Color3, -- ColorShift_Top
	air: Color3,
	far: Color3, -- Atmosphere.Decay
	haze: number,
	glare: number,
	cloud: Color3,
	tint: Color3,
	colour: number, -- saturation
}
local NIGHT: Key = {
	at = 0,
	bright = 1.1,
	exposure = 0.4,
	inside = rgb(34, 40, 52),
	outside = rgb(62, 72, 96),
	sun = rgb(0, 0, 0),
	air = rgb(38, 46, 62),
	far = rgb(18, 22, 32),
	haze = 1.0,
	glare = 0,
	cloud = rgb(30, 34, 44),
	tint = rgb(236, 242, 255),
	colour = -0.22,
}
local KEYS: { Key } = {
	NIGHT,
	{
		at = 5.4,
		bright = 1.0,
		exposure = 0.5,
		inside = rgb(52, 56, 68),
		outside = rgb(134, 138, 158),
		sun = rgb(0, 0, 0),
		air = rgb(92, 98, 116),
		far = rgb(120, 92, 84),
		haze = 2.0,
		glare = 0.1,
		cloud = rgb(92, 88, 100),
		tint = rgb(240, 242, 255),
		colour = -0.14,
	},
	{
		at = 6,
		bright = 1.5,
		exposure = 0.55,
		inside = rgb(58, 54, 58),
		outside = rgb(164, 154, 156),
		sun = rgb(40, 20, 6),
		air = rgb(168, 150, 146),
		far = rgb(186, 122, 96),
		haze = 2.3,
		glare = 0.3,
		cloud = rgb(206, 164, 150),
		tint = rgb(250, 244, 246),
		colour = -0.10,
	},
	{
		at = 6.7,
		bright = 1.9,
		exposure = 0.05,
		inside = rgb(30, 28, 28),
		outside = rgb(92, 86, 84),
		sun = rgb(74, 40, 14),
		air = rgb(212, 186, 160),
		far = rgb(200, 140, 100),
		haze = 2.4,
		glare = 0.5,
		cloud = rgb(255, 214, 182),
		tint = rgb(255, 247, 238),
		colour = -0.08,
	},
	{
		at = 9,
		bright = 2.7,
		exposure = 0,
		inside = rgb(42, 41, 40),
		outside = rgb(118, 118, 116),
		sun = rgb(34, 24, 12),
		air = rgb(202, 206, 208),
		far = rgb(150, 156, 160),
		haze = 1.5,
		glare = 0.2,
		cloud = rgb(250, 248, 244),
		tint = rgb(255, 252, 246),
		colour = -0.08,
	},
	{
		at = 13,
		bright = 3.0,
		exposure = -0.05,
		inside = rgb(46, 46, 46),
		outside = rgb(126, 128, 130),
		sun = rgb(20, 16, 10),
		air = rgb(204, 210, 216),
		far = rgb(140, 152, 164),
		haze = 1.2,
		glare = 0.1,
		cloud = rgb(252, 252, 252),
		tint = rgb(255, 252, 247),
		colour = -0.08,
	},
	{
		at = 16,
		bright = 2.8,
		exposure = 0,
		inside = rgb(44, 41, 38),
		outside = rgb(116, 110, 104),
		sun = rgb(56, 38, 16),
		air = rgb(214, 204, 188),
		far = rgb(170, 146, 122),
		haze = 1.6,
		glare = 0.3,
		cloud = rgb(255, 242, 226),
		tint = rgb(255, 249, 240),
		colour = -0.06,
	},
	{
		at = 17.4,
		bright = 2.5,
		exposure = 0.05,
		inside = rgb(40, 34, 30),
		outside = rgb(104, 92, 82),
		sun = rgb(108, 62, 18),
		air = rgb(232, 190, 146),
		far = rgb(196, 118, 72),
		haze = 2.0,
		glare = 0.55,
		cloud = rgb(255, 212, 172),
		tint = rgb(255, 245, 232),
		colour = -0.03,
	},
	{
		-- The sun has just gone: no more shadows, but the whole sky still lights the ground
		at = 18,
		bright = 1.6,
		exposure = 0.6,
		inside = rgb(66, 59, 59),
		outside = rgb(172, 156, 152),
		sun = rgb(48, 24, 6),
		air = rgb(186, 152, 134),
		far = rgb(196, 112, 74),
		haze = 2.1,
		glare = 0.35,
		cloud = rgb(214, 160, 140),
		tint = rgb(252, 244, 240),
		colour = -0.06,
	},
	{
		at = 18.6,
		bright = 1.2,
		exposure = 0.55,
		inside = rgb(54, 53, 64),
		outside = rgb(140, 134, 156),
		sun = rgb(20, 8, 0),
		air = rgb(126, 112, 122),
		far = rgb(170, 96, 74),
		haze = 2.0,
		glare = 0.2,
		cloud = rgb(150, 112, 112),
		tint = rgb(248, 242, 248),
		colour = -0.10,
	},
	{
		at = 19.8,
		bright = 1.1,
		exposure = 0.4,
		inside = rgb(34, 40, 52),
		outside = rgb(64, 74, 98),
		sun = rgb(0, 0, 0),
		air = rgb(40, 48, 66),
		far = rgb(24, 28, 40),
		haze = 1.0,
		glare = 0,
		cloud = rgb(34, 38, 50),
		tint = rgb(236, 242, 255),
		colour = -0.22,
	},
	{
		at = 24,
		bright = 1.1,
		exposure = 0.4,
		inside = rgb(34, 40, 52),
		outside = rgb(62, 72, 96),
		sun = rgb(0, 0, 0),
		air = rgb(38, 46, 62),
		far = rgb(18, 22, 32),
		haze = 1.0,
		glare = 0,
		cloud = rgb(30, 34, 44),
		tint = rgb(236, 242, 255),
		colour = -0.22,
	},
}

local function blend(a: any, b: any, t: number): any
	return if typeof(a) == "Color3" then a:Lerp(b, t) else a + (b - a) * t
end

local function find(class: string, parent: Instance): any
	local o = parent:FindFirstChildOfClass(class :: any)
	if not o then
		o = Instance.new(class)
		o.Parent = parent
	end
	return o
end

-- How dark it is, 0 by day to 1 at night: for lamps, dials and windows.
function Sky.dark(clock: number, weather: Weather): number
	local day = math.clamp(math.min(clock - 5.6, 18.9 - clock) / 1.2, 0, 1)
	return math.clamp(1 - day * (1 - 0.35 * weather.rain - 0.25 * weather.fog), 0, 1)
end

function Sky.apply(clock: number, weather: Weather)
	clock %= 24
	local a, b = KEYS[1], KEYS[2]
	for i = 2, #KEYS do
		if clock <= KEYS[i].at then
			a, b = KEYS[i - 1], KEYS[i]
			break
		end
	end
	local t = math.clamp((clock - a.at) / (b.at - a.at), 0, 1)
	t = t * t * (3 - 2 * t)
	local k: any = {}
	for name, value in a :: any do
		k[name] = blend(value, (b :: any)[name], t)
	end
	local cloud = math.max(weather.cloud, weather.rain * 0.95, weather.snow * 0.9)
	local dull = math.clamp((cloud - 0.55) / 0.4, 0, 1) -- the sun is behind cloud
	local grey = Color3.new(1, 1, 1):Lerp(rgb(236, 240, 246), dull)
	local function dim(c: Color3, by: number): Color3
		local v = (c.R + c.G + c.B) / 3
		return c:Lerp(Color3.new(v, v, v * 1.02), dull * 0.8):Lerp(Color3.new(), 1 - by)
	end

	Lighting.GeographicLatitude, Lighting.ClockTime = 42.6, clock
	Lighting.Brightness = k.bright * (1 - 0.62 * dull)
	Lighting.ExposureCompensation = k.exposure + 0.12 * dull
	Lighting.ShadowSoftness = 0.15 + 0.75 * dull
	-- Little of the sky's own colour in the shade: more turns grey plastic navy blue
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0.18, 1
	Lighting.Ambient = dim(k.inside, 1)
	Lighting.OutdoorAmbient = dim(k.outside, 1 + 0.12 * dull)
	Lighting.ColorShift_Top = k.sun:Lerp(Color3.new(), dull)
	local sky = find("Sky", Lighting)
	if sky.SkyboxUp ~= PICTURES.SkyboxUp then
		for name, id in PICTURES do
			sky[name] = id
		end
	end
	sky.SunAngularSize, sky.MoonAngularSize, sky.StarCount = 4, 3, 4200
	local air = find("Atmosphere", Lighting)
	air.Density = 0.27
		+ 0.10 * dull
		+ 0.30 * weather.fog
		+ 0.06 * weather.rain
		+ 0.14 * weather.snow
	air.Offset = 0.15 * (1 - weather.fog)
	air.Haze = k.haze + 1.1 * dull + 4 * weather.fog
	air.Glare = k.glare * (1 - dull)
	-- Roblox multiplies the haze by its own sky blue; this takes it back out, fully once the sky is grey
	local much = 0.3 + 0.7 * dull
	local function unblue(c: Color3): Color3
		return Color3.new(
			math.min(1, c.R * (1 + 0.25 * much - 0.10 * dull)),
			c.G * (1 - 0.06 * much),
			c.B * (1 - 0.15 * much - 0.09 * dull)
		)
	end
	air.Color = unblue(dim(k.air, 1 - 0.1 * weather.rain))
	air.Decay = unblue(dim(k.far, 1 - 0.15 * weather.rain))
	local grade = find("ColorCorrectionEffect", Lighting)
	-- Contrast turns dim things solid black, so it goes as the light does
	grade.Contrast = (0.09 - 0.05 * dull) * (1 - Sky.dark(clock, weather))
	grade.Saturation, grade.TintColor = k.colour - 0.12 * dull, k.tint:Lerp(grey, dull * 0.6)
	local bloom = find("BloomEffect", Lighting)
	bloom.Intensity, bloom.Size, bloom.Threshold = 0.30, 24, 1.75
	local rays = find("SunRaysEffect", Lighting)
	rays.Intensity, rays.Spread = 0.05 * (1 - dull), 0.7
	local clouds = find("Clouds", workspace.Terrain)
	clouds.Cover, clouds.Density = 0.25 + 0.68 * cloud, 0.18 + 0.62 * cloud
	clouds.Color = dim(k.cloud, 1 - 0.45 * weather.rain)
end

return Sky
