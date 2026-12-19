package com.denfop.integration.eventhelper;

import cpw.mods.fml.common.Loader;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import ic2.core.IC2;
import ic2.core.util.LogCategory;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.world.World;
import net.minecraftforge.event.world.BlockEvent;

import java.lang.reflect.Method;

/** Optional bridge to EventHelper's Bukkit protection checks without a client-side dependency. */
public final class EventHelperCompat {
    private static final String EVENT_HELPER_MOD_ID = "EventHelper";
    private static final String EVENT_UTILS_CLASS = "com.gamerforea.eventhelper.util.EventUtils";
    private static volatile Method cantBreakMethod;
    private static volatile boolean lookupAttempted;
    private static volatile boolean lookupWarningLogged;

    @SubscribeEvent
    public void onBlockBreak(BlockEvent.BreakEvent event) {
        if (event == null || event.world == null || event.world.isRemote
                || !Loader.isModLoaded(EVENT_HELPER_MOD_ID)) {
            return;
        }

        EntityPlayer player = event.getPlayer();
        if (player == null) {
            return;
        }

        try {
            Method method = findCantBreakMethod();
            if (method == null || Boolean.TRUE.equals(method.invoke(null, player, event.world, event.x, event.y, event.z))) {
                event.setCanceled(true);
            }
        } catch (ReflectiveOperationException | RuntimeException exception) {
            // If the optional protection API is present but unusable, fail closed instead of
            // allowing a modded tool to bypass a server's region protections.
            event.setCanceled(true);
            if (!lookupWarningLogged) {
                lookupWarningLogged = true;
                IC2.log.warn(LogCategory.Block, exception,
                        "EventHelper protection check failed; cancelling block breaks.");
            }
        }
    }

    private static Method findCantBreakMethod() throws ReflectiveOperationException {
        Method cached = cantBreakMethod;
        if (cached != null) {
            return cached;
        }
        if (lookupAttempted) {
            return null;
        }
        synchronized (EventHelperCompat.class) {
            if (cantBreakMethod != null) {
                return cantBreakMethod;
            }
            if (lookupAttempted) {
                return null;
            }
            lookupAttempted = true;
            Class<?> eventUtils = Class.forName(EVENT_UTILS_CLASS, false, EventHelperCompat.class.getClassLoader());
            cantBreakMethod = eventUtils.getMethod("cantBreak", EntityPlayer.class, World.class,
                    int.class, int.class, int.class);
            return cantBreakMethod;
        }
    }
}
