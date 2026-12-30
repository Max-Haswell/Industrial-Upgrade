import struct
import unittest
from pathlib import Path


TEXTURES = Path(__file__).resolve().parents[1] / "src/main/resources/assets/industrialupgrade/textures/blocks"


class WebMapTextureTest(unittest.TestCase):
    def test_base_machine_metadata_zero_uses_a_real_registered_icon(self):
        source = (Path(__file__).resolve().parents[1] / "src/main/java/com/denfop/block/mechanism/BlockBaseMachine.java").read_text()
        self.assertIn("System.arraycopy(iconBuffer[1], 0, iconBuffer[0], 0, iconBuffer[1].length);", source)

    def test_registered_blocks_with_custom_icon_registration_never_leave_block_icon_unset(self):
        root = Path(__file__).resolve().parents[1] / "src/main/java/com/denfop/block"
        for source_path in root.rglob("*.java"):
            source = source_path.read_text(encoding="utf-8")
            if "registerBlockIcons" not in source:
                continue
            self.assertNotRegex(source, r"registerBlockIcons\s*\([^)]*\)\s*\{\s*}")
        for relative in (
            "adminpanel/BlockAdminPanel.java",
            "base/BlockTank.java",
            "doublemolecular/BlockDoubleMolecularTransformer.java",
            "mechanism/BlockUpgrade.java",
            "molecular/BlockMolecularTransformer.java",
            "oilgetter/BlockOilGetter.java",
            "sintezator/BlockSintezator.java",
        ):
            source = (root / relative).read_text(encoding="utf-8")
            self.assertIn('registerIcon("minecraft:blocks/iron_block")', source)

    def test_metadata_icon_lookups_use_bounds_checked_fallback(self):
        root = Path(__file__).resolve().parents[1] / "src/main/java/com/denfop/block"
        for source_path in root.rglob("*.java"):
            source = source_path.read_text(encoding="utf-8")
            self.assertNotRegex(source, r"return\s+(?:this\.)?(?:iconBuffer|IIconsList|main_iconBuffer1)\[blockMeta\]\[")
        utility = (root / "BlockIconUtil.java").read_text(encoding="utf-8")
        self.assertIn("metadata < icons.length", utility)
        self.assertIn("index < row.length", utility)
        self.assertIn("Blocks.iron_block.getIcon(0, 0)", utility)

    def test_cable_renderer_lookup_is_safe_before_renderer_map_initialization(self):
        source = (Path(__file__).resolve().parents[1] / "src/main/java/com/denfop/proxy/ClientProxy.java").read_text()
        self.assertIn("if (this.renders == null)", source)
        self.assertIn('if (renderer == null && "cable".equals(name))', source)
        self.assertIn("RenderingRegistry.registerBlockHandler(renderer);", source)
        self.assertIn("return renderer == null ? -1 : renderer.getRenderId();", source)

    def test_cable_block_never_returns_a_null_icon(self):
        source = (Path(__file__).resolve().parents[1] / "src/main/java/com/denfop/block/cable/BlockCable.java").read_text()
        icon_method = source.split("public IIcon getIcon(int side, int meta)", 1)[1].split("public String getUnlocalizedName", 1)[0]
        self.assertIn("Blocks.iron_block.getIcon(0, 0)", icon_method)
        self.assertNotIn("return null;", icon_method)
        contextual_icon_method = source.split("public IIcon getIcon(IBlockAccess", 1)[1].split("public MovingObjectPosition", 1)[0]
        self.assertIn("if (!(tileEntity instanceof TileEntityCable))", contextual_icon_method)
        self.assertNotIn("return null;", contextual_icon_method)

    def test_mineral_ore_textures_exist_as_valid_pngs(self):
        for name in ("caravky_ore.png", "electrium_ore.png", "invar_ore.png"):
            texture = TEXTURES / name
            self.assertTrue(texture.is_file(), f"Web-map texture missing: {name}")
            with texture.open("rb") as stream:
                self.assertEqual(stream.read(8), b"\x89PNG\r\n\x1a\n")

    def test_split_atlas_cells_are_materialized_as_resources(self):
        atlas_count = 0
        for atlas in TEXTURES.glob("*.png"):
            if "." in atlas.stem and atlas.stem.rsplit(".", 1)[-1].isdigit():
                continue
            with atlas.open("rb") as stream:
                header = stream.read(24)
            if header[:8] != b"\x89PNG\r\n\x1a\n":
                continue
            width, height = struct.unpack(">II", header[16:24])
            if height != 32 or width not in (192, 384):
                continue
            atlas_count += 1
            for index in range(width // height):
                self.assertTrue(
                    atlas.with_name(f"{atlas.stem}.{index}.png").is_file(),
                    f"Web-map resource missing for atlas cell {atlas.stem}.{index}",
                )
        self.assertGreater(atlas_count, 0)


if __name__ == "__main__":
    unittest.main()
