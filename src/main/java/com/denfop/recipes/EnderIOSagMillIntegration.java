package com.denfop.recipes;

import crazypants.enderio.machine.crusher.CrusherRecipeManager;
import crazypants.enderio.machine.recipe.Recipe;
import crazypants.enderio.machine.recipe.RecipeBonusType;
import crazypants.enderio.machine.recipe.RecipeInput;
import crazypants.enderio.machine.recipe.RecipeOutput;
import net.minecraft.item.ItemStack;
import net.minecraftforge.oredict.OreDictionary;

import java.util.List;

/** EnderIO's SAG Mill has a separate registry and does not consume IC2 macerator recipes. */
public final class EnderIOSagMillIntegration {
    private EnderIOSagMillIntegration() {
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
            CrusherRecipeManager.getInstance().addRecipe(new Recipe(
                    new RecipeInput(input.copy(), true), CrusherRecipeManager.ORE_ENERGY_COST,
                    RecipeBonusType.MULTIPLY_OUTPUT, new RecipeOutput(output)));
        }
    }
}
