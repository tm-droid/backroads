--!strict
-- Wind: gusts that travel over the county. Grass follows the engine's own wind; trees near the camera lean from the
-- foot, tall ones slowly and a little, weeds quickly and more.
local Wind = {}
Wind.force = 0.3 -- 0 still, 1 a storm
local WAY = Vector3.new(0.86, 0, -0.51) -- it blows from the west
local PACE = 34 -- studs a second that a gust travels
local since = 1

-- How hard it blows at a place just now
function Wind.at(x: number, z: number, now: number): number
	local along = x * WAY.X + z * WAY.Z - now * PACE
	local across = x * WAY.Z - z * WAY.X
	local gust = math.noise(along / 260, across / 420, now / 23) * 1.5 + 0.45
	return Wind.force * math.clamp(0.25 + gust, 0.1, 1.4)
end

-- The turn of a plant this tall (studs) about its foot; much is how far to go along with it, 0 to 1
local ACROSS = Vector3.new(0, 1, 0):Cross(WAY)
function Wind.lean(x: number, z: number, tall: number, now: number, much: number): CFrame
	local blow = Wind.at(x, z, now)
	local beat = 9.5 / math.sqrt(math.max(2, tall)) -- radians a second
	local phase = (x * 0.37 + z * 0.71) % 6.28
	local most = math.rad(math.clamp(20 / tall, 0.35, 5)) * much
	local swing = 0.55 + 0.45 * math.sin(now * beat + phase)
	local side = 0.3 * math.sin(now * beat * 1.31 + phase * 2)
	return CFrame.fromAxisAngle(ACROSS, most * blow * swing)
		* CFrame.fromAxisAngle(WAY, most * blow * side)
end

function Wind.step(dt: number)
	since += dt
	if since < 0.5 then
		return
	end
	since = 0
	local rain, snow = workspace:GetAttribute("Rain") or 0, workspace:GetAttribute("Snowing") or 0
	local fog = workspace:GetAttribute("Fog") or 0
	local goal = (0.28 + 0.2 * (workspace:GetAttribute("Cloud") or 0) + 0.4 * rain + 0.3 * snow)
		* (1 - 0.8 * math.min(1, fog))
	Wind.force += (goal - Wind.force) * 0.05
	local eye = workspace.CurrentCamera.CFrame.Position
	workspace.GlobalWind = WAY * 26 * Wind.at(eye.X, eye.Z, workspace:GetServerTimeNow() % 86400)
end

return Wind
