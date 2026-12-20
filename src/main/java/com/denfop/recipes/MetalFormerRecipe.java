package com.denfop.recipes;

import com.denfop.IUItem;
import com.denfop.register.RegisterOreDict;
import ic2.api.recipe.RecipeInputOreDict;
import ic2.api.recipe.Recipes;
import net.minecraft.item.ItemStack;
import net.minecraftforge.oredict.OreDictionary;

public class MetalFormerRecipe {
    public static final String[] recipe = {"ingot", "plate", "ingot"};
    public static final String[] recipe1 = {"plate", "casing", "stik"};

    public static void init() {
        for (int j = 0; j < recipe.length; j++)
            for (int i = 0; i < RegisterOreDict.itemNames().size(); i++) {
                if (j == 0)
                    addmolot(recipe[j] + RegisterOreDict.itemNames().get(i), new ItemStack(IUItem.plate, 1, i), 1);

                if (j != 2 && j != 0)
                    addmolot(recipe[j] + RegisterOreDict.itemNames().get(i), recipe1[j] + RegisterOreDict.itemNames().get(i), 1);
                if (j == 2)
                    addExtruding(recipe[j] + RegisterOreDict.itemNames().get(i), recipe1[j] + RegisterOreDict.itemNames().get(i), 1);

            }
        for (int j = 0; j < recipe.length; j++)
            for (int i = 0; i < RegisterOreDict.itemNames1().size(); i++) {
                if (j != 2)
                    addmolot(recipe[j] + RegisterOreDict.itemNames1().get(i), recipe1[j] + RegisterOreDict.itemNames1().get(i), 1);
            }
    }

    public static void addmolot(String input, String output, int n) {
        java.util.List<ItemStack> outputs = OreDictionary.getOres(output);
        if (outputs == null || outputs.isEmpty() || outputs.get(0) == null) {
            return;
        }
        ItemStack stack = outputs.get(0).copy();
        stack.stackSize = n;
        Recipes.metalformerRolling.addRecipe(new RecipeInputOreDict(input, 1), null, stack);
    }

    public static void addmolot(String input, ItemStack output, int n) {

        if (output == null) {
            return;
        }
        ItemStack stack = output.copy();
        stack.stackSize = n;
        Recipes.metalformerRolling.addRecipe(new RecipeInputOreDict(input, 1), null, stack);
    }

    public static void addExtruding(String input, String output, int n) {
        java.util.List<ItemStack> outputs = OreDictionary.getOres(output);
        if (outputs == null || outputs.isEmpty() || outputs.get(0) == null) {
            return;
        }
        ItemStack stack = outputs.get(0).copy();
        stack.stackSize = n;
        Recipes.metalformerExtruding.addRecipe(new RecipeInputOreDict(input, 1), null, stack);
    }
}
