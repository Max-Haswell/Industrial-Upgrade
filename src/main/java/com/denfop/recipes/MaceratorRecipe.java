package com.denfop.recipes;

import com.denfop.register.RegisterOreDict;
import cpw.mods.fml.common.Loader;
import ic2.api.recipe.RecipeInputOreDict;
import ic2.api.recipe.Recipes;
import net.minecraft.item.ItemStack;
import net.minecraftforge.oredict.OreDictionary;

public class MaceratorRecipe {
    public static final String[] recipe = {"ore", "ingot"};
    public static final String[] recipe1 = {"crushed", "dust"};
    public static final int[] number = {2, 1};

    public static void recipe() {
        if (!Loader.isModLoaded("aobd")) {
            for (int j = 0; j < recipe.length; j++)
                for (int i = 0; i < RegisterOreDict.itemNames().size(); i++) {
                    if (i != 4 && i != 5 && i != 13 && i != 6 && i != 9)
                        addmacerator(recipe[j] + RegisterOreDict.itemNames().get(i), recipe1[j] + RegisterOreDict.itemNames().get(i), number[j]);

                }
            for (int j = 1; j < recipe.length; j++)
                for (int i = 0; i < RegisterOreDict.itemNames1().size(); i++) {
                    addmacerator(recipe[j] + RegisterOreDict.itemNames1().get(i), recipe1[j] + RegisterOreDict.itemNames1().get(i), number[j]);

                }


        }

        // These mod ores are not guaranteed to have an IC2 recipe to replace, and
        // must remain processable even when Another One Bites The Dust is installed.
        addmacerator("orePlatinum", "crushedPlatinum", 2);
        addmacerator("oreCobalt", "crushedCobalt", 2);
        if (Loader.isModLoaded("EnderIO")) {
            EnderIOSagMillIntegration.registerOreRecipes();
        }
        if (Loader.isModLoaded("ThermalExpansion")) {
            ThermalExpansionPulverizerIntegration.registerOreRecipes();
        }
    }

    public static void addmacerator(String input, String output, int n) {
        // Silver crushing is intentionally left to the existing foreign recipe.
        if ("dustSilver".equals(output) || "crushedSilver".equals(output)) {
            return;
        }
        java.util.List<ItemStack> outputs = OreDictionary.getOres(output);
        if (outputs == null || outputs.isEmpty() || outputs.get(0) == null) {
            return;
        }
        ItemStack stack = outputs.get(0).copy();
        stack.stackSize = n;
        Recipes.macerator.addRecipe(new RecipeInputOreDict(input, 1), null, stack);
    }

}
