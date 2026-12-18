package com.denfop.block;

import net.minecraft.init.Blocks;
import net.minecraft.util.IIcon;

/** Defensive icon lookup for legacy metadata blocks queried by renderers and scanners. */
public final class BlockIconUtil {
    private BlockIconUtil() {
    }

    public static IIcon get(IIcon[][] icons, int metadata, int index) {
        if (icons != null && metadata >= 0 && metadata < icons.length) {
            IIcon[] row = icons[metadata];
            if (row != null && index >= 0 && index < row.length && row[index] != null) {
                return row[index];
            }
        }
        return Blocks.iron_block.getIcon(0, 0);
    }
}
