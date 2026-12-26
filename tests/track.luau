--!strict
-- A flat test track: moves a car body under the forces Car.step gives, with no Roblox.
return function(Car: any, spec: any, surface: string, weather: any, slope: number?)
	local G = 9.81
	local w = {
		x = 0,
		y = 0,
		yaw = 0,
		vf = 0,
		vr = 0,
		yawRate = 0,
		z = 0,
		vz = 0,
		pitch = 0,
		vp = 0,
		roll = 0,
		vroll = 0,
		time = 0,
		af = 0,
		ar = 0,
	}
	local toFront, toRear = spec.wheelbase * (1 - spec.front), spec.wheelbase * spec.front
	local at = {
		{ toFront, -spec.track / 2 },
		{ toFront, spec.track / 2 },
		{ -toRear, -spec.track / 2 },
		{ -toRear, spec.track / 2 },
	}
	local self = {
		body = w,
		state = Car.new(spec),
		controls = {
			throttle = 0,
			brake = 0,
			clutch = 0,
			handbrake = 0,
			steer = 0,
			starter = false,
			ignition = true,
		},
		assists = { abs = false, traction = false, autoClutch = true, autoGears = true },
		condition = { engine = 1, brakes = 1, tyres = 1 },
		cargo = { on = 0, trail = 0, ahead = 0, up = 0 }, -- metres from the middle of the weight, and above the road
		under = {} :: { [number]: string }, -- a different surface under one wheel
		rough = nil :: any, -- Rough.luau, for an uneven track
	}
	-- pitch > 0 is nose up, roll > 0 is right side down
	function self.step(dt: number)
		local contacts = {}
		for i, p in at do
			contacts[i] = {
				touching = -(w.z + p[1] * w.pitch - p[2] * w.roll) > -spec.travel,
				compression = -(w.z + p[1] * w.pitch - p[2] * w.roll),
				rate = -(w.vz + p[1] * w.vp - p[2] * w.vroll),
				forward = w.vf - w.yawRate * p[2],
				right = w.vr + w.yawRate * p[1],
				surface = self.under[i] or surface,
			}
			if self.rough then
				local c, s = math.cos(w.yaw), math.sin(w.yaw)
				local h, quick = self.rough.under(
					contacts[i].surface,
					w.x + c * p[1] - s * p[2],
					w.y + s * p[1] + c * p[2],
					w.vf * c - w.vr * s,
					w.vf * s + w.vr * c
				)
				contacts[i].compression += h
				contacts[i].rate += quick
			end
		end
		local forces = Car.step(
			spec,
			self.state,
			self.controls,
			self.assists,
			weather,
			self.condition,
			contacts,
			dt
		)
		local F, R, U, yaw, pitch, roll = 0, 0, 0, 0, 0, 0
		for i, f in forces do
			F += f.forward
			R += f.right
			U += f.up
			yaw += at[i][1] * f.right - at[i][2] * f.forward
			pitch += at[i][1] * f.up + spec.height * f.forward
			roll += -at[i][2] * f.up + spec.height * f.right
		end
		F += Car.drag(spec, w.vf)
		local c = self.cargo
		local along, other = Car.share(spec, c.on, c.trail)
		yaw -= c.ahead * R * other
		pitch -= c.ahead * U * other + (spec.height - c.up) * F * along
		roll -= (spec.height - c.up) * R * other
		F, R, U = F * (1 - along), R * (1 - other), U * (1 - other)
		F -= spec.mass * G * (slope or 0)
		w.af, w.ar = F / spec.mass, R / spec.mass
		w.vf += (w.af + w.vr * w.yawRate) * dt
		w.vr += (w.ar - w.vf * w.yawRate) * dt
		w.yawRate += yaw / spec.inertia.yaw * dt
		w.vz += (U / spec.mass - G) * dt
		w.vp += pitch / spec.inertia.pitch * dt
		w.vroll += -(-roll) / spec.inertia.roll * dt
		w.z += w.vz * dt
		w.pitch += w.vp * dt
		w.roll += w.vroll * dt
		w.yaw += w.yawRate * dt
		w.x += (w.vf * math.cos(w.yaw) - w.vr * math.sin(w.yaw)) * dt
		w.y += (w.vf * math.sin(w.yaw) + w.vr * math.cos(w.yaw)) * dt
		w.time += dt
	end
	function self.run(seconds: number, done: (() -> boolean)?): boolean
		for _ = 1, math.ceil(seconds * 60) do
			self.step(1 / 60)
			if done and done() then
				return true
			end
		end
		return false
	end
	-- Engine running, warm, in a gear, moving at a speed
	function self.at(speed: number, gear: number)
		w.vf = speed
		self.state.running, self.state.heat = true, 88
		self.state.gear, self.state.wanted = gear, gear
		for _, wheel in self.state.wheels do
			wheel.spin = speed / spec.radius
		end
		self.state.engine = math.max(
			spec.idle / 60 * 2 * math.pi,
			math.abs(speed / spec.radius * Car.ratio(spec, self.state))
		)
	end
	return self
end
