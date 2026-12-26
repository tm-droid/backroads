--!strict
-- The county's clock and weather. They live in attributes on workspace, which every player's side draws from:
-- Clock (hours), Cloud, Rain, Snowing, Fog (what is in the air now), Wet, Snow (what is lying on the road).
local RunService = game:GetService("RunService")
local Weather = {}
Weather.DAY = 48 * 60 -- seconds for a whole day; nights go by faster than days
Weather.fixed = false -- for tests: stop the clock and the changes

type Sky = {
	cloud: number,
	rain: number,
	snow: number,
	fog: number,
	weight: number,
	minutes: { number },
}
local SKIES: { [string]: Sky } = {
	clear = { cloud = 0.25, rain = 0, snow = 0, fog = 0, weight = 5, minutes = { 8, 16 } },
	fair = { cloud = 0.5, rain = 0, snow = 0, fog = 0, weight = 4, minutes = { 6, 12 } },
	overcast = { cloud = 0.9, rain = 0, snow = 0, fog = 0.05, weight = 2.5, minutes = { 5, 9 } },
	drizzle = { cloud = 0.92, rain = 0.35, snow = 0, fog = 0.12, weight = 1.5, minutes = { 4, 7 } },
	rain = { cloud = 1, rain = 1, snow = 0, fog = 0.15, weight = 1.2, minutes = { 4, 8 } },
	fog = { cloud = 0.7, rain = 0, snow = 0, fog = 0.75, weight = 0.8, minutes = { 4, 6 } },
	snow = { cloud = 0.95, rain = 0, snow = 1, fog = 0.2, weight = 0.7, minutes = { 6, 10 } },
}
Weather.names = SKIES

local random = Random.new()
local now = { cloud = 0.35, rain = 0, snow = 0, fog = 0 }
local goal, left = SKIES.fair, 300
local wet, lying = 0, 0
local clock = 16.4 -- everyone's first drive starts in the good light

local function choose(): Sky
	local total = 0
	for _, s in SKIES do
		total += if s == goal then 0 else s.weight
	end
	local at = random:NextNumber(0, total)
	for _, s in SKIES do
		if s ~= goal then
			at -= s.weight
			if at <= 0 then
				return s
			end
		end
	end
	return SKIES.fair
end

local function publish()
	workspace:SetAttribute("Clock", clock)
	workspace:SetAttribute("Cloud", now.cloud)
	workspace:SetAttribute("Rain", now.rain)
	workspace:SetAttribute("Snowing", now.snow)
	workspace:SetAttribute("Fog", now.fog)
	workspace:SetAttribute("Wet", wet)
	workspace:SetAttribute("Snow", lying)
end

local function step(dt: number)
	local night = clock < 5.5 or clock > 19.5
	clock = (clock + 24 / Weather.DAY * dt * (if night then 1.7 else 0.86)) % 24
	left -= dt
	if left <= 0 then
		goal = choose()
		left = random:NextNumber(goal.minutes[1], goal.minutes[2]) * 60
	end
	-- Clouds gather over a minute or so before anything falls
	local slow = 1 - math.exp(-dt / 35)
	for k, v in now :: any do
		local to = (goal :: any)[k]
		if (k == "rain" or k == "snow") and to > 0 and now.cloud < 0.8 then
			to = 0
		end
		(now :: any)[k] = v + (to - v) * slow
	end
	-- Roads wet in about a minute and dry in four; snow takes three to settle, and rain washes it off
	wet = math.clamp(wet + (if now.rain > 0.08 then now.rain * dt / 60 else -dt / 240), 0, 1)
	lying = math.clamp(
		lying + (if now.snow > 0.2 then now.snow * dt / 180 else -dt / 420) - now.rain * dt / 120,
		0,
		1
	)
end

-- For tests: a named sky and hour at once, and hold them there
function Weather.hold(name: string, hour: number?)
	goal = SKIES[name] or goal
	now = { cloud = goal.cloud, rain = goal.rain, snow = goal.snow, fog = goal.fog }
	wet, lying = goal.rain, goal.snow
	clock = hour or clock
	Weather.fixed = true
	publish()
end

function Weather.start()
	publish()
	local since = 0
	RunService.Heartbeat:Connect(function(dt)
		since += dt
		if since > 0.5 then
			if not Weather.fixed then
				step(since)
				publish()
			end
			since = 0
		end
	end)
end

return Weather
