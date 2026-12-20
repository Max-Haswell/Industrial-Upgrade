package com.denfop.recipes;

import cofh.api.modhelpers.ThermalExpansionHelper;
import net.minecraft.item.ItemStack;
import net.minecraftforge.oredict.OreDictionary;

import java.util.List;

/** Thermal Expansion keeps pulverizer recipes in its own registry. */
public final class ThermalExpansionPulverizerIntegration {
    private ThermalExpansionPulverizerIntegration() {
    }

    public static void registerOreRecipes() {
        registerOre("orePlatinum", "crushedPlatinum");
        registerOre("oreCobalt", "crushedCobalt");
    }

    private static void registerOre(String oreName, String crushedName) {
        List<ItemStack> inputs = OreDictionary.getOres(oreName);
        List<ItemStack> outputs = OreDictionary.getOres(crushedName);
        if (inputs == null || inputs.isEmpty() || outputs == null || outputs.isEmpty() || outputs.get(0) == null) {
            return;
        }
        for (ItemStack input : inputs) {
            if (input == null) {
                continue;
            }
            ItemStack output = outputs.get(0).copy();
            output.stackSize = 2;
            ThermalExpansionHelper.addPulverizerRecipe(4000, input.copy(), output, null);
        }
    }
}
