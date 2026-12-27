package com.denfop.api.utils.textures;

import cpw.mods.fml.common.FMLLog;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.IIconRegister;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.renderer.texture.TextureMap;
import net.minecraft.client.resources.IResource;
import net.minecraft.client.resources.IResourceManager;
import net.minecraft.util.IIcon;
import net.minecraft.util.ResourceLocation;
import org.apache.logging.log4j.Level;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.awt.image.RasterFormatException;
import java.io.IOException;

public class TextureAtlasSheet extends TextureAtlasSprite {
    private final int index;
    private final int rows;
    private final int columns;

    private TextureAtlasSheet(String name, int index, int rows, int columns) {
        super(name);
        this.index = index;
        this.rows = rows;
        this.columns = columns;
    }

    public static IIcon[] unstitchIcons(IIconRegister iconRegister, String name, int columns, int rows) {
        if (iconRegister == null || name == null || rows <= 0 || columns <= 0) {
            throw new IllegalArgumentException("Texture atlas name, registration target, rows, and columns must be valid.");
        }
        long iconCount = (long) rows * columns;
        if (iconCount > Integer.MAX_VALUE) {
            throw new IllegalArgumentException("Texture atlas contains too many icons: " + iconCount);
        }
        if (!(iconRegister instanceof TextureMap)) {
            throw new IllegalArgumentException("Texture atlas icons require a Minecraft TextureMap.");
        }
        TextureMap textureMap = (TextureMap) iconRegister;
        int numIcons = (int) iconCount;
        IIcon[] icons = new IIcon[numIcons];
        for (int i = 0; i < numIcons; i++) {
            String texName = name + "." + i;
            TextureAtlasSheet texture = new TextureAtlasSheet(texName, i, rows, columns);
            textureMap.setTextureEntry(texName, texture);
            icons[i] = texture;
        }
        return icons;
    }

    @Override
    public boolean hasCustomLoader(IResourceManager manager, ResourceLocation location) {
        return true;
    }

    @Override
    public boolean load(IResourceManager manager, ResourceLocation location) {
        location = new ResourceLocation(location.getResourceDomain(), location.getResourcePath().replace("." + index, ""));
        int split = location.getResourcePath().indexOf(':');
        if (split != -1)
            location = new ResourceLocation(location.getResourceDomain(), location.getResourcePath().substring(0, split));
        location = new ResourceLocation(location.getResourceDomain(), "textures/blocks/" + location.getResourcePath() + ".png");

        BufferedImage image;
        try {
            IResource resource = manager.getResource(location);
            try (java.io.InputStream input = resource.getInputStream()) {
                image = ImageIO.read(input);
            }
        } catch (IOException ex) {
            FMLLog.log(Level.WARN, "Failed to load sub-texture from {0}: {1}", location.getResourcePath(), ex.getLocalizedMessage());
            return true;
        }
        if (image == null || image.getWidth() <= 0 || image.getHeight() <= 0
                || image.getWidth() % columns != 0 || image.getHeight() % rows != 0) {
            FMLLog.log(Level.WARN, "Invalid texture atlas sheet dimensions for {0}.", location.getResourcePath());
            return true;
        }

        int mipmapLevels = Minecraft.getMinecraft().gameSettings.mipmapLevels;

        int cellWidth = image.getWidth() / columns;
        int cellHeight = image.getHeight() / rows;
        int x = index % columns;
        int y = index / columns;

        BufferedImage subImage;
        try {
            subImage = image.getSubimage(x * cellWidth, y * cellHeight, cellWidth, cellHeight);
        } catch (RasterFormatException ex) {
            FMLLog.log(Level.WARN, "Failed to load sub-texture from %s - %sx%s: %s", location.getResourcePath(), image.getWidth(), image.getHeight(), ex.getLocalizedMessage());
            return true;
        }
        this.height = subImage.getHeight();
        this.width = subImage.getWidth();
        int[] rgbaData = new int[this.height * this.width];
        subImage.getRGB(0, 0, this.width, this.height, rgbaData, 0, this.width);
        int[][] imageData = new int[1 + mipmapLevels][];
        imageData[0] = rgbaData;
        framesTextureData.add(imageData);
        return false;
    }

}
