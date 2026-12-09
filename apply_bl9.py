"""Make the BF1 HE mortar deploy the BL 9.2 siege gun (GBR_BL9), through FrostyMcpPlugin.

usage: python apply_bl9.py vehicle   re-point the mortar's spawned vehicle (before Complete Bundles)
       python apply_bl9.py buffs     optional stronger gun stats (before Complete Bundles)
       python apply_bl9.py res       add the animation RES (after EVERY Complete Bundles run)

Needs Frosty Editor open with your project and `pip install mcp`. Set FROSTY_MCP_SERVER to the path
of FrostyMcpPlugin's MCP_Server/mcp_frosty.py. Nothing is saved: press Ctrl+S, then Launch.
"""
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = os.environ.get("FROSTY_MCP_SERVER", "mcp_frosty.py")

HE = "Gameplay/Gadgets/Support/Mortar/Mortar_HE"
HE_PROJ = "75ac3b23-4d9c-88d1-baa4-52f32abfdd4d"   # VehicleProjectileEntityData
HE_FIRING_FUNC = "00000000-0000-0000-0000-000000000007"  # the mortar's own FiringFunctionData

BL9_REF = {"ref_type": "External", "file_guid": "86193936-7a6d-4adf-821d-c4fbb1977f1f",
           "class_guid": "efb07b81-bba3-413e-af40-221cc104c21d",
           "asset": "Xpack1/Gameplay/Vehicles/GBR_BL9/GBR_BL9"}

WD = "Xpack1/Gameplay/Vehicles/common/WeaponData/GBR_BL9/"
HE_FIRING, HE_FIRE_FUNC = WD + "GBR_BL9_Artillery_Firing", "dda77371-3d42-488c-82e5-f80f4823d733"
GAS_FIRING, GAS_FIRE_FUNC = WD + "GBR_BL9_Mortar_Gas", "daa14184-2da7-4387-8780-a24609bfe602"
SMOKE_FIRING, SMOKE_FIRE_FUNC = WD + "GBR_BL9_Mortar_Smoke", "80014bb8-fc45-4180-982f-2805f7542cbe"
SHELL = "XPack1/Gameplay/Vehicles/common/WeaponData/GBR_BL9/GBR_BL9_Artillery_Shell"
SHELL_BULLET = "98b219ee-1469-41c8-8c01-ffb276d76a52"     # BulletEntityData
SHELL_EXPLOSION = "00000000-0000-0000-0000-000000000006"  # VeniceExplosionEntityData

RELOAD = "FireLogic.ReloadInfoArray[0].ReloadTime"

EDITS = {
    "vehicle": [(HE, HE_PROJ, "Vehicle", BL9_REF)],
    "buffs": [
        (HE, HE_FIRING_FUNC, "Ammo.AutoReplenishDelay", 5.0),
        (HE_FIRING, HE_FIRE_FUNC, RELOAD, 0.5),
        (GAS_FIRING, GAS_FIRE_FUNC, RELOAD, 0.5),
        (SMOKE_FIRING, SMOKE_FIRE_FUNC, RELOAD, 0.5),
        (SHELL, SHELL_EXPLOSION, "BlastDamage", 200.0),
        (SHELL, SHELL_EXPLOSION, "InnerBlastRadius", 5.0),
        (SHELL, SHELL_EXPLOSION, "BlastRadius", 20.0),
        (SHELL, SHELL_EXPLOSION, "ShockwaveRadius", 30.0),
        (SHELL, SHELL_BULLET, "StartDamage", 20.0),
        (SHELL, SHELL_BULLET, "EndDamage", 20.0),
    ],
}

BUNDLE = "win32/gameplay/weapons/bundling/weaponsbundlecommon"
RES = ["xpack1/gameplay/vehicles/gbr_bl9/animtrackdata/4ed337c3-2371-420b-9ca8-48dedb421c92_propertytrack_01"]


async def call(session, tool, **args):
    res = await session.call_tool(tool, args)
    text = "".join(getattr(c, "text", "") for c in res.content)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"success": False, "raw": text}


def show(value):
    return value.get("asset") if isinstance(value, dict) else value


async def main(mode):
    failures = 0
    params = StdioServerParameters(command=sys.executable, args=[SERVER])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            if mode == "res":
                for name in RES:
                    result = await call(s, "add_to_bundle", bundle=BUNDLE, kind="res", name=name)
                    ok = result.get("success")
                    failures += not ok
                    state = ("added" if result.get("added") else "already there") if ok else f"FAIL {result}"
                    print(f"{name.rsplit('/', 1)[-1]}: {state}")
            else:
                for asset, guid, path, value in EDITS[mode]:
                    target = {"name": asset, "class_guid": guid, "path": path}
                    old = (await call(s, "get_ebx_field", **target)).get("value")
                    result = await call(s, "set_ebx_field", value=json.dumps(value), **target)
                    new = (await call(s, "get_ebx_field", **target)).get("value")
                    ok = result.get("success")
                    failures += not ok
                    print(f"{asset.rsplit('/', 1)[-1]} {path}: {show(old)} -> {show(new)}" + ("" if ok else f"  FAIL {result}"))
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("vehicle", "buffs", "res"):
        sys.exit(__doc__)
    sys.exit(asyncio.run(main(sys.argv[1])))
