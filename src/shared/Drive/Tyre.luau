--!strict
-- How hard a tyre can push on each surface. Real units: newtons, metres, seconds.
local Tyre = {}

export type Weather = { wet: number, snow: number, winter: boolean? } -- 0 to 1 each; winter tyres fitted
Tyre.WINTER = 1.5 -- times the grip on snow and ice
export type Surface = {
	dry: number, -- peak grip
	wet: number,
	snow: number,
	stretch: number, -- how much further a tyre slips before its peak, 1 on tarmac
	shape: number, -- how sharply grip falls past the peak: 1.5 sharp, 1.2 gentle
	roll: number, -- rolling resistance
}

Tyre.Surfaces = {
	Tarmac = { dry = 0.98, wet = 0.74, snow = 0.28, stretch = 1, shape = 1.5, roll = 0.013 },
	Concrete = { dry = 0.94, wet = 0.70, snow = 0.28, stretch = 1, shape = 1.5, roll = 0.013 },
	Gravel = { dry = 0.62, wet = 0.55, snow = 0.27, stretch = 2.0, shape = 1.25, roll = 0.030 },
	Dirt = { dry = 0.60, wet = 0.38, snow = 0.26, stretch = 2.0, shape = 1.25, roll = 0.040 },
	Grass = { dry = 0.48, wet = 0.28, snow = 0.24, stretch = 1.8, shape = 1.25, roll = 0.070 },
	Ice = { dry = 0.12, wet = 0.07, snow = 0.16, stretch = 0.8, shape = 1.4, roll = 0.012 },
} :: { [string]: Surface }

Tyre.PEAK_SPIN = 0.10 -- slip ratio at peak grip on tarmac
Tyre.PEAK_ANGLE = 0.14 -- tangent of the slip angle at peak grip, about 8 degrees
Tyre.STRETCH_LENGTH = 0.5 -- metres rolled before the tyre reaches its full push

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

-- Peak grip, and how loose the ground behaves, for the weather. Snow covers rain.
function Tyre.ground(name: string, weather: Weather): (number, number, number, number)
	local s = Tyre.Surfaces[name] or Tyre.Surfaces.Tarmac
	local wet, snow = math.clamp(weather.wet, 0, 1), math.clamp(weather.snow, 0, 1)
	local grip = lerp(lerp(s.dry, s.wet, wet), s.snow, snow)
	if weather.winter then
		grip *= lerp(if name == "Ice" then Tyre.WINTER else 0.96, Tyre.WINTER, snow)
	end
	return grip,
		lerp(s.stretch, 1.8, snow),
		lerp(s.shape, 1.25, snow),
		s.roll + 0.004 * wet + 0.025 * snow
end

-- Push for a given slip. `spin` and `angle` are normalised so that 1 is peak grip.
-- Returns forces along and across the wheel, in the direction of the slip.
function Tyre.push(
	spin: number,
	angle: number,
	load: number,
	grip: number,
	shape: number
): (number, number)
	local slip = math.sqrt(spin * spin + angle * angle)
	if slip < 1e-6 or load <= 0 then
		return 0, 0
	end
	local stiff = math.tan(math.pi / (2 * shape))
	local force = grip * load * math.sin(shape * math.atan(stiff * slip))
	return force * spin / slip, force * angle / slip
end

return Tyre
