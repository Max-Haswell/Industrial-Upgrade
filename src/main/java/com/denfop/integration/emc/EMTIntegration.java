package com.denfop.integration.emc;

import emt.init.EMTBlocks;
import net.minecraft.block.Block;

public class EMTIntegration {
    public static Block panel;
    public static Block panel1;

    public static void init() {
        Block[] solarBlocks = EMTBlocks.solars;
        panel = solarBlocks != null && solarBlocks.length > 0 ? solarBlocks[0] : null;
        panel1 = solarBlocks != null && solarBlocks.length > 1 ? solarBlocks[1] : null;
    }
}
