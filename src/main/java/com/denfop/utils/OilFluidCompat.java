package com.denfop.utils;

import com.denfop.block.base.BlocksItems;
import net.minecraftforge.fluids.Fluid;
import net.minecraftforge.fluids.FluidStack;

import java.util.Locale;

/** Normalizes compatible third-party crude-oil fluids to IU's refinery input fluid. */
public final class OilFluidCompat {
    private OilFluidCompat() {
    }

    public static FluidStack normalizeRefineryInput(FluidStack stack) {
        if (stack == null || stack.getFluid() == null) {
            return null;
        }
        Fluid refineryOil = BlocksItems.getFluid("fluidneft");
        if (stack.getFluid() == refineryOil) {
            return stack;
        }
        String name = stack.getFluid().getName();
        if (name == null) {
            return null;
        }
        String normalizedName = name.toLowerCase(Locale.ENGLISH);
        if (!(normalizedName.equals("oil") || normalizedName.contains("crude")
                || normalizedName.contains("neft"))) {
            return null;
        }
        return new FluidStack(refineryOil, stack.amount);
    }

    public static boolean isRefineryInput(Fluid fluid) {
        if (fluid == null) {
            return false;
        }
        FluidStack normalized = normalizeRefineryInput(new FluidStack(fluid, 1));
        return normalized != null;
    }
}
