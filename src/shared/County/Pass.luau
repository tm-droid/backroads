--!strict
-- Who drove past a standing school bus. Fair by the numbers: nobody who could not have stopped in time, once for each
-- stop, and only on the bus's own road.
local Pass = {}

local HARD = 7.5 -- braking anyone can manage on a dry road, m/s²
local NOTICE = 1.6 -- seconds to see the red lamps, with the delay of the network, and get a foot on the brake
local REACH, BESIDE = 400, 34 -- studs along the road and to its side

export type Driver = { key: any, position: Vector3, velocity: Vector3 }
export type Stop = {
	side: { [any]: number },
	free: { [any]: boolean }, -- could not have stopped, or has paid already
}

-- braking: what the road allows in this weather, m/s²
function Pass.new(position: Vector3, facing: Vector3, drivers: { Driver }, braking: number?): Stop
	local hard = (braking or HARD) / 0.28 -- studs/s²
	local stop: Stop = { side = {}, free = {} }
	for _, d in drivers do
		local to = position - d.position
		local along = to:Dot(facing)
		local toward = d.velocity:Dot(facing) * (if along > 0 then 1 else -1) -- how fast it closes in
		if to.Magnitude < REACH and toward > 0 then
			local left = math.abs(along) - 19 -- half a bus
			if left - toward * NOTICE < toward * toward / (2 * hard) then
				stop.free[d.key] = true
			end
		end
	end
	return stop
end

-- The drivers who have just gone past its middle
function Pass.step(stop: Stop, position: Vector3, facing: Vector3, drivers: { Driver }): { any }
	local caught = {}
	for _, d in drivers do
		local to = d.position - position
		local along = to:Dot(facing)
		if to.Magnitude > 160 or (to - facing * along).Magnitude > BESIDE then
			stop.side[d.key] = nil
			continue
		end
		local now = if along > 0 then 1 else -1
		if stop.side[d.key] == -now and d.velocity.Magnitude > 6 and not stop.free[d.key] then
			stop.free[d.key] = true
			table.insert(caught, d.key)
		end
		stop.side[d.key] = now
	end
	return caught
end

return Pass
