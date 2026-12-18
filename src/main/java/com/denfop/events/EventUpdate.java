package com.denfop.events;

import com.denfop.Constants;
import com.denfop.utils.ModUtils;
import cpw.mods.fml.common.FMLCommonHandler;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import cpw.mods.fml.common.gameevent.TickEvent;
import net.minecraft.util.ChatComponentText;
import net.minecraft.util.EnumChatFormatting;
import net.minecraft.util.StatCollector;
import net.minecraft.util.StringUtils;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.URL;
import java.net.URLConnection;
import java.nio.charset.StandardCharsets;

public class EventUpdate {
    private final UpdateCheckThread thread;

    private int delay = 40;

    private boolean playerNotified = false;

    public EventUpdate() {
        this.thread = new UpdateCheckThread();
        this.thread.start();
    }

    @SubscribeEvent
    public void tickStart(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.START)
            return;
        if (this.delay > 0) {
            this.delay--;
            return;
        }
        if (!this.playerNotified && this.thread.isComplete()) {
            this.playerNotified = true;
            FMLCommonHandler.instance().bus().unregister(this);
            if (this.thread.getVersion().replaceFirst("^[vV]", "").equals(Constants.MOD_VERSION.replaceFirst("^[vV]", ""))) {

                return;
            }
            event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.AQUA + "" + EnumChatFormatting.BOLD + StatCollector.translateToLocal("updatemod4") + " " + EnumChatFormatting.RESET + EnumChatFormatting.BOLD + StatCollector.translateToLocal("updatemod") + EnumChatFormatting.RESET + EnumChatFormatting.GREEN + "" + EnumChatFormatting.BOLD + this.thread.getVersion()));
            event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.BLUE + "" + EnumChatFormatting.BOLD + "[IU] " + StatCollector.translateToLocal("updatemod5")));
            event.player.addChatComponentMessage(new ChatComponentText(this.thread.getChangelog()));
            event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.BLUE + "" + EnumChatFormatting.BOLD + "[IU] " + StatCollector.translateToLocal("updatemod2")));
            event.player.addChatComponentMessage(new ChatComponentText(this.thread.getDownload()));


        } else if (this.thread.isFailed()) {
            this.playerNotified = true;
            FMLCommonHandler.instance().bus().unregister(this);
            event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.DARK_PURPLE + StatCollector.translateToLocal("updatemod4") + EnumChatFormatting.RED + StatCollector.translateToLocal("updatemod3")));
            if (!StringUtils.isNullOrEmpty(this.thread.getNote()[0]))
                event.player.addChatComponentMessage(new ChatComponentText(EnumChatFormatting.RED + this.thread.getNote()[0]));
        }
    }

    public static class UpdateCheckThread extends Thread {
        private final String[] note = new String[5];
        private volatile String version = null;
        private volatile boolean complete = false;

        private volatile boolean failed = false;
        private volatile String changelogurl = null;
        private volatile String download = null;

        public void run() {
            ModUtils.info("[Update Checker] Thread Started");
            final String baseUrl = "https://raw.githubusercontent.com/ZelGimi/industrialupgrade/1.7.10-dev/";
            try (BufferedReader reader = openReader(new URL(baseUrl + "version.txt"))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    int separator = line.indexOf(':');
                    if (separator < 0) {
                        continue;
                    }
                    String value = line.substring(separator + 1).trim();
                    if (line.startsWith("Version")) {
                        this.version = value;
                    } else if (line.startsWith("CurseForge")) {
                        this.download = value;
                    } else if (line.startsWith("Changelog")) {
                        String changelogFile = value;
                        this.changelogurl = baseUrl + "changelog.txt";
                        readChangelog(new URL(baseUrl + changelogFile));
                    }
                }
                if (this.download != null && this.version != null) {
                    this.complete = true;
                    ModUtils.info("[Update Checker] Thread Finished");
                } else {
                    this.note[0] = "[Invalid Response]";
                    this.failed = true;
                }
            } catch (Exception e) {
                ModUtils.info("[Update Checker] Check Failed: " + e.getClass().getSimpleName() + ": " + e.getMessage());
                this.note[0] = e.getClass().getSimpleName();
                this.failed = true;
            }
        }

        private void readChangelog(URL changelogURL) throws IOException {
            try (BufferedReader reader = openReader(changelogURL)) {
                String line;
                boolean matchingVersion = false;
                int noteIndex = 0;
                while ((line = reader.readLine()) != null) {
                    if (line.startsWith("#")) {
                        continue;
                    }
                    int separator = line.indexOf(':');
                    if (separator >= 0) {
                        matchingVersion = this.version.equals(line.substring(separator + 1).trim());
                        continue;
                    }
                    if (!matchingVersion || noteIndex >= this.note.length) {
                        continue;
                    }
                    int dot = line.indexOf('.');
                    String description = dot >= 0 ? line.substring(dot + 1).trim() : line.trim();
                    this.note[noteIndex++] = "- " + description;
                }
            }
        }

        private static BufferedReader openReader(URL url) throws IOException {
            URLConnection connection = url.openConnection();
            connection.setConnectTimeout(5000);
            connection.setReadTimeout(5000);
            return new BufferedReader(new InputStreamReader(connection.getInputStream(), StandardCharsets.UTF_8));
        }

        public String getVersion() {
            return this.version;
        }

        public String getChangelog() {
            return this.changelogurl;
        }

        public String getDownload() {
            return this.download;
        }

        public String[] getNote() {
            return this.note;
        }

        public boolean isComplete() {
            return this.complete;
        }

        public boolean isFailed() {
            return this.failed;
        }
    }
}
