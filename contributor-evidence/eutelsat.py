"""Compare the four local frames against the GSOC EUTELSAT W4 OPM."""
from pathlib import Path

import numpy as np
from anise.astro import LocalFrame, Opm, Orbit

path = Path("data/tests/ccsds/opm/eutelsat_w4.opm")
fields = dict(line.split(" = ", 1) for line in path.read_text().splitlines() if " = " in line)
mu = float(fields["GM"].split()[0])
state = Opm.from_ccsds_opm_file(str(path)).orbit
r, v = state.radius_km(), state.velocity_km_s()
orbit = Orbit.from_cartesian(*r, *v, state.epoch, state.frame.with_mu_km3_s2(mu))
inc, node, arg = np.radians([float(fields[k].split()[0]) for k in
                             ("INCLINATION", "RA_OF_ASC_NODE", "ARG_OF_PERICENTER")])
ascending = np.array([np.cos(node), np.sin(node), 0.])
normal = np.array([np.sin(node)*np.sin(inc), -np.cos(node)*np.sin(inc), np.cos(inc)])
peri = np.cos(arg)*ascending + np.sin(arg)*np.cross(normal, ascending)
radial = r / np.linalg.norm(r)
tangent = v / np.linalg.norm(v)
for name, columns in {
    "EQW": (ascending, np.cross(normal, ascending), normal),
    "PQW": (peri, np.cross(normal, peri), normal),
    "NTW": (np.cross(tangent, normal), tangent, normal),
    "LVLH": (np.cross(normal, radial), -normal, -radial),
}.items():
    frame = LocalFrame.from_name(name)
    dcm = orbit.dcm3x3_to_inertial(frame)
    err = np.linalg.norm(dcm.rot_mat - np.column_stack(columns))
    print(name, "OPM axis error (Frobenius)", err)
    assert err < 1e-6  # GSOC publishes rounded Cartesian and Keplerian values.
    assert dcm.rot_mat_dt is None
    assert abs(np.linalg.det(dcm.rot_mat) - 1) < 1e-12

# Central differences along the local two-body trajectory, independent of the rate formulas.
def axes(dt):
    a = -mu*r / np.linalg.norm(r)**3
    jerk = -mu*(v - 3*r*np.dot(r, v)/np.dot(r, r)) / np.linalg.norm(r)**3
    pos = r + dt*v + dt**2*a/2 + dt**3*jerk/6
    vel = v + dt*a + dt**2*jerk/2
    h = np.cross(pos, vel)
    h /= np.linalg.norm(h)
    t = vel / np.linalg.norm(vel)
    z = -pos / np.linalg.norm(pos)
    return {"NTW": np.column_stack((np.cross(t,h),t,h)),
            "LVLH": np.column_stack((np.cross(-h,z),-h,z))}

for name in ("NTW", "LVLH"):
    rotating = orbit.dcm_to_inertial(LocalFrame.from_name(name))
    inertial = orbit.dcm_to_inertial(LocalFrame.from_name(name + "_INERTIAL"))
    np.testing.assert_array_equal(rotating.rot_mat, inertial.rot_mat)
    assert inertial.rot_mat_dt is None
    dt = 0.25
    error = np.max(np.abs(rotating.rot_mat_dt - (axes(dt)[name] - axes(-dt)[name])/(2*dt)))
    print(name, "max derivative error (/s)", error)
    assert error < 1e-12

for token in ("ICRF", "ICRS", "EME2000", "J2000", "NTW_ROTATING"):
    try:
        LocalFrame.from_name(token)
    except ValueError:
        continue
    raise AssertionError(token)
print("4 axes, 2 transport rates and 5 rejected non-local or redundant names passed")
