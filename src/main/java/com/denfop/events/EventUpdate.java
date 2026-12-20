package com.denfop.events;

import com.denfop.Constants;
import com.denfop.utils.ModUtils;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import cpw.mods.fml.common.FMLCommonHandler;
import cpw.mods.fml.common.event.FMLServerStartedEvent;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import cpw.mods.fml.common.gameevent.TickEvent;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.util.ChatComponentText;
import net.minecraft.util.EnumChatFormatting;
import net.minecraftforge.event.entity.EntityJoinWorldEvent;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.URL;
import java.net.URLConnection;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.atomic.AtomicBoolean;

/** Checks GitHub's latest published release after a client enters a world or the server starts. */
public class EventUpdate {
    private static final String RELEASE_API = "https://api.github.com/repos/Max-Haswell/Industrial-Upgrade/releases/latest";
    private static final AtomicBoolean CLIENT_CHECK_STARTED = new AtomicBoolean(false);
    private static final AtomicBoolean SERVER_CHECK_STARTED = new AtomicBoolean(false);

    private volatile UpdateCheckThread clientCheck;
    private boolean clientNotified;

    @SubscribeEvent
    public void onClientPlayerJoinWorld(EntityJoinWorldEvent event) {
        if (!event.world.isRemote || !(event.entity instanceof EntityPlayer)) {
            return;
        }
        if (CLIENT_CHECK_STARTED.compareAndSet(false, true)) {
            this.clientCheck = new UpdateCheckThread(false);
            this.clientCheck.start();
        }
    }

    @SubscribeEvent
    public void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !event.player.worldObj.isRemote || this.clientNotified) {
            return;
        }
        UpdateCheckThread check = this.clientCheck;
        if (check == null || !check.isComplete()) {
            return;
        }
        this.clientNotified = true;
        if (check.isUpdateAvailable()) {
            event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.BLUE + "[IU] "
                    + EnumChatFormatting.YELLOW + "A new version is available: " + check.getVersion()));
            event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.AQUA
                    + check.getReleaseUrl()));
        }
        FMLCommonHandler.instance().bus().unregister(this);
    }

    @SubscribeEvent
    public void onServerStarted(FMLServerStartedEvent event) {
        if (SERVER_CHECK_STARTED.compareAndSet(false, true)) {
            new UpdateCheckThread(true).start();
        }
    }

    public static final class UpdateCheckThread extends Thread {
        private final boolean serverCheck;
        private volatile boolean complete;
        private volatile boolean updateAvailable;
        private volatile String version;
        private volatile String releaseUrl;

        private UpdateCheckThread(boolean serverCheck) {
            super("Industrial Upgrade release checker");
            this.serverCheck = serverCheck;
            setDaemon(true);
        }

        @Override
        public void run() {
            try {
                URLConnection connection = new URL(RELEASE_API).openConnection();
                connection.setConnectTimeout(5000);
                connection.setReadTimeout(5000);
                connection.setRequestProperty("Accept", "application/vnd.github+json");
                connection.setRequestProperty("User-Agent", "Industrial-Upgrade-Update-Checker");
                JsonObject release;
                try (BufferedReader reader = new BufferedReader(new InputStreamReader(
                        connection.getInputStream(), StandardCharsets.UTF_8))) {
                    release = new JsonParser().parse(reader).getAsJsonObject();
                }
                this.version = release.get("tag_name").getAsString();
                this.releaseUrl = release.get("html_url").getAsString();
                this.updateAvailable = parseVersion(this.version) > parseVersion(Constants.MOD_VERSION);
                if (this.serverCheck) {
                    if (this.updateAvailable) {
                        ModUtils.info("[Update Checker] New version available: " + this.version + " - " + this.releaseUrl);
                    } else {
                        ModUtils.info("[Update Checker] Industrial Upgrade is up to date (" + Constants.MOD_VERSION + ").");
                    }
                }
            } catch (Exception e) {
                ModUtils.info("[Update Checker] Check failed: " + e.getClass().getSimpleName() + ": " + e.getMessage());
            } finally {
                this.complete = true;
            }
        }

        private static int parseVersion(String value) {
            String digits = value == null ? "" : value.replaceFirst("^[vV]", "");
            try {
                return Integer.parseInt(digits);
            } catch (NumberFormatException ignored) {
                return -1;
            }
        }

        public boolean isComplete() {
            return this.complete;
        }

        public boolean isUpdateAvailable() {
            return this.updateAvailable;
        }

        public String getVersion() {
            return this.version;
        }

        public String getReleaseUrl() {
            return this.releaseUrl;
        }
    }
}
