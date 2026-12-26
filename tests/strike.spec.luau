--!strict
return function(T: any)
	local Strike = require(script.Parent.Parent.src.shared.Drive.Strike)
	-- One car of 1200 kg in metres, met by another that nothing slows down
	local function drive(at: number, side: number, v: number, other: number, turn: number): any
		local a = { x = 0, z = 0, hx = 0, hz = -1, long = 2.2, wide = 0.82 }
		local b = {
			x = side,
			z = -at,
			hx = math.sin(turn),
			hz = -math.cos(turn),
			long = 2.3,
			wide = 0.85,
		}
		local mass, inertia = 1200, 1200 * (4.4 ^ 2 + 1.64 ^ 2) / 12
		local vx, vz, spin, yaw = 0, -v, 0, 0
		local out = { depth = 0, fast = 0, spin = 0, touched = false }
		local dt = 1 / 60
		for _ = 1, 180 do
			b.x += b.hx * other * dt
			b.z += b.hz * other * dt
			a.x += vx * dt
			a.z += vz * dt
			yaw += spin * dt
			a.hx, a.hz = -math.sin(yaw), -math.cos(yaw)
			local t = Strike.meet(a, b)
			if t then
				local rx, rz = t.x - a.x, t.z - a.z
				local jx, jz = Strike.blow(
					a,
					t,
					vx + spin * rz - b.hx * other,
					vz - spin * rx - b.hz * other,
					mass,
					inertia,
					2.5
				)
				vx, vz = vx + jx / mass, vz + jz / mass
				spin += (rz * jx - rx * jz) / inertia
				out.touched, out.depth = true, math.max(out.depth, t.depth)
			end
			out.fast = math.max(out.fast, math.sqrt(vx * vx + vz * vz))
			out.spin = math.max(out.spin, math.abs(spin))
		end
		return out
	end
	T.test("cars apart do not touch, and the way out points away", function()
		local a = { x = 0, z = 0, hx = 0, hz = -1, long = 2, wide = 1 }
		T.ok(
			Strike.meet(a, { x = 2.1, z = 0, hx = 0, hz = -1, long = 2, wide = 1 }) == nil,
			"touch at 2.1 m"
		)
		local t = Strike.meet(a, { x = 1.8, z = 0, hx = 0, hz = -1, long = 2, wide = 1 }) :: any
		T.ok(t and t.nx < -0.99 and math.abs(t.depth - 0.2) < 1e-6, "pushed the wrong way")
	end)
	T.test("a crash shoves and spins a car but never flings it", function()
		for _, c in
			{
				{ "head-on", 12, 0, 8, 12, math.pi },
				{ "head-on, half over", 12, 0.9, 8, 12, math.pi },
				{ "fast head-on", 20, 0.3, 25, 25, math.pi },
				{ "hit from the side", 6, -9, 8, 12, math.pi / 2 },
				{ "run into from behind", -8, 0, 2, 13, 0 },
				{ "into a standing car", 10, 0.4, 15, 0, 0 },
			}
		do
			local r = drive(c[2], c[3], c[4], c[5], c[6])
			local most = math.max(c[4], c[5]) + 2.6
			print(
				("         %s: deepest %.2f m, fastest %.1f m/s, spin %.1f"):format(
					c[1],
					r.depth,
					r.fast,
					r.spin
				)
			)
			T.ok(r.touched, c[1] .. ": never touched")
			T.ok(r.depth < 0.95, ("%s: %.2f m into each other"):format(c[1], r.depth))
			T.ok(r.fast <= most * 1.25, ("%s: flung at %.1f m/s"):format(c[1], r.fast))
			T.ok(r.spin < 9, ("%s: spins at %.1f"):format(c[1], r.spin))
		end
	end)
end
