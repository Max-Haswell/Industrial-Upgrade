package com.denfop;

import aroma1997.uncomplication.enet.EnergyNetGlobal;
import com.denfop.api.Recipes;
import com.denfop.api.recipe.ListRecipes;
import com.denfop.api.upgrade.BaseUpgradeSystem;
import com.denfop.api.upgrade.UpgradeSystem;
import com.denfop.audio.AudioManager;
import com.denfop.block.base.BlocksItems;
import com.denfop.events.EventUpdate;
import com.denfop.events.TickHandlerIU;
import com.denfop.integration.adv.AdvFix;
import com.denfop.integration.compactsolar.CompactSolarIntegration;
import com.denfop.integration.crafttweaker.CTCore;
import com.denfop.integration.emc.EMTIntegration;
import com.denfop.integration.forestry.FIntegration;
import com.denfop.integration.neiresources.NeiInit;
import com.denfop.integration.pams.PamsIntegration;
import com.denfop.integration.wireless.WirelessIntegration;
import com.denfop.item.modules.EnumQuarryModules;
import com.denfop.item.modules.EnumSpawnerModules;
import com.denfop.item.upgrade.ItemUpgradePanelKit;
import com.denfop.network.NetworkManager;
import com.denfop.proxy.CommonProxy;
import com.denfop.register.Register;
import com.denfop.register.RegisterOreDict;
import com.denfop.tab.IUTab;
import com.denfop.tiles.mechanism.EnumUpgradesMultiMachine;
import com.denfop.tiles.overtimepanel.EnumType;
import com.denfop.utils.KeyboardIU;
import com.denfop.utils.Keys;
import com.denfop.utils.ListInformation;
import com.denfop.world.GenOre;
import cpw.mods.fml.common.*;
import cpw.mods.fml.common.Mod.EventHandler;
import cpw.mods.fml.common.event.*;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import cpw.mods.fml.common.gameevent.PlayerEvent;
import cpw.mods.fml.common.network.NetworkRegistry;
import ic2.api.energy.EnergyNet;
import ic2.core.util.SideGateway;
import net.minecraft.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.oredict.OreDictionary;

import java.util.ArrayList;
import java.util.List;


@SuppressWarnings("unused")
@Mod(modid = Constants.MOD_ID, name = Constants.MOD_NAME, version = Constants.MOD_VERSION, dependencies = Constants.DEPENDENCES, acceptedMinecraftVersions = Constants.ACCEPTED_MINECRAFT_VERSIONS)
public class IUCore {

    public static final IUTab tabssp;
    public static final IUTab tabssp2;
    public static final IUTab tabssp3;
    public static final IUTab tabssp4;
    public static final IUTab tabssp1;
    public static final List<ItemStack> list = new ArrayList<>();
    public static final List<ItemStack> get_ore = new ArrayList<>();

    public static final List<ItemStack> get_ingot = new ArrayList<>();
    @Mod.Instance("industrialupgrade")
    public static IUCore instance;
    @SidedProxy(clientSide = "com.denfop.proxy.ClientProxy", serverSide = "com.denfop.proxy.CommonProxy")
    public static CommonProxy proxy;
    @SidedProxy(
            clientSide = "com.denfop.utils.KeyboardClient",
            serverSide = "com.denfop.utils.KeyboardIU"
    )
    public static KeyboardIU keyboard;
    public static SideGateway<NetworkManager> network;
    @SidedProxy(clientSide = "com.denfop.audio.AudioManagerClient", serverSide = "com.denfop.audio.AudioManager")
    public static AudioManager audioManager;
    public static IUAchievements achievements;

    static {
        tabssp = new IUTab(0, "sspblocks");
        tabssp1 = new IUTab(1, "sspmodules");
        tabssp2 = new IUTab(2, "ssptools");
        tabssp3 = new IUTab(3, "sspitems");
        tabssp4 = new IUTab(4, "sspores");
        IUCore.instance = new IUCore();
        IUCore.network = new SideGateway<>("com.denfop.network.NetworkManager", "com.denfop.network.NetworkManagerClient");

    }


    public static void initENet() {
        EnergyNet.instance = EnergyNetGlobal.initialize();
    }

    public static boolean isSimulating() {
        return !FMLCommonHandler.instance().getEffectiveSide().isClient();
    }

    @Mod.EventHandler
    public void preInit(final FMLPreInitializationEvent event) {
        Config.config(event);
        IUItem.register_mineral();

        BlocksItems.init();
        NetworkRegistry.INSTANCE.registerGuiHandler(this, proxy);


        Register.register();
        Register.registertiles();

        MinecraftForge.EVENT_BUS.register(new TickHandlerIU());
        FMLCommonHandler.instance().bus().register(new TickHandlerIU());
        MinecraftForge.EVENT_BUS.register(this);
        RegisterOreDict.oredict();
        proxy.integration();
        proxy.load();
        proxy.initCore();
        GenOre.init();
        Keys.instance = IUCore.keyboard;
        IUCore.audioManager.initialize();
        achievements = new IUAchievements();
        ListInformation.init();
        UpgradeSystem.system = new BaseUpgradeSystem();
        Recipes.recipes = new ListRecipes();

    }

    private static void addOreDictionaryFirstIfPresent(List<ItemStack> target, String oreName) {
        List<ItemStack> entries = OreDictionary.getOres(oreName);
        if (entries != null && !entries.isEmpty() && !target.contains(entries.get(0))) {
            target.add(entries.get(0));
        }
    }

    @SubscribeEvent
    public void getore(OreDictionary.OreRegisterEvent event) {
        String oreClass = event.Name;
        if (oreClass.startsWith("ore")) {
            if (oreClass.equals("oreChargedCertusQuartz"))
                return;
            if (oreClass.equals("oreCertusQuartz"))
                return;
            if (get_ore == null) {

                assert false;
                get_ore.addAll(OreDictionary.getOres(oreClass));
            } else if (!get_ore.contains(OreDictionary.getOres(oreClass).get(0))) {
                get_ore.addAll(OreDictionary.getOres(oreClass));

            }


        }
        if (Loader.isModLoaded("Thaumcraft")) {
            addOreDictionaryFirstIfPresent(get_ore, "oreInfusedAir");
            addOreDictionaryFirstIfPresent(get_ore, "oreInfusedEarth");
            addOreDictionaryFirstIfPresent(get_ore, "oreInfusedEntropy");
            addOreDictionaryFirstIfPresent(get_ore, "oreInfusedFire");
            addOreDictionaryFirstIfPresent(get_ore, "oreInfusedOrder");
            addOreDictionaryFirstIfPresent(get_ore, "oreInfusedWater");
            addOreDictionaryFirstIfPresent(get_ore, "oreAmber");
            addOreDictionaryFirstIfPresent(get_ore, "oreCinnabar");
        }
        if (oreClass.startsWith("ingot")) {
            String temp = oreClass.substring(5);
            String tempore = "ore" + temp;
            if (get_ingot == null) {
                if (OreDictionary.getOres(tempore).size() >= 1)
                    get_ingot.add(OreDictionary.getOres(oreClass).get(0));

            } else {
                if (OreDictionary.getOres(tempore).size() >= 1) {
                    if (!get_ingot.contains(OreDictionary.getOres(oreClass).get(0))) {
                        get_ingot.add(OreDictionary.getOres(oreClass).get(0));

                    }
                }
            }
        }
        if (oreClass.startsWith("gem")) {
            String temp = oreClass.substring(3);
            String tempore = "ore" + temp;
            if (get_ingot == null) {
                if (OreDictionary.getOres(tempore).size() >= 1)
                    get_ingot.add(OreDictionary.getOres(oreClass).get(0));

            } else {
                if (OreDictionary.getOres(tempore).size() >= 1) {
                    if (!get_ingot.contains(OreDictionary.getOres(oreClass).get(0))) {
                        get_ingot.add(OreDictionary.getOres(oreClass).get(0));

                    }
                }
            }
        }
        if (Loader.isModLoaded("Thaumcraft")) {
            addOreDictionaryFirstIfPresent(get_ingot, "shardAir");
            addOreDictionaryFirstIfPresent(get_ingot, "shardEarth");
            addOreDictionaryFirstIfPresent(get_ingot, "shardEntropy");
            addOreDictionaryFirstIfPresent(get_ingot, "shardFire");
            addOreDictionaryFirstIfPresent(get_ingot, "shardOrder");
            addOreDictionaryFirstIfPresent(get_ingot, "shardWater");
            addOreDictionaryFirstIfPresent(get_ingot, "gemAmber");
            addOreDictionaryFirstIfPresent(get_ingot, "clusterCinnabar");
        }
        if (oreClass.startsWith("shard")) {
            String temp = oreClass.substring(5);
            String tempore = "ore" + temp;
            if (get_ingot == null) {
                if (OreDictionary.getOres(tempore).size() >= 1)
                    get_ingot.add(OreDictionary.getOres(oreClass).get(0));

            } else {
                if (OreDictionary.getOres(tempore).size() >= 1) {
                    if (!get_ingot.contains(OreDictionary.getOres(oreClass).get(0))) {
                        get_ingot.add(OreDictionary.getOres(oreClass).get(0));

                    }
                }
            }
        }
        if (oreClass.startsWith("ore")) {
            if (oreClass.equals("oreChargedCertusQuartz"))
                return;
            if (oreClass.equals("oreCertusQuartz"))
                return;
            String temp = oreClass.substring(3);

            if (OreDictionary.getOres("gem" + temp) == null || OreDictionary.getOres("gem" + temp).size() < 1) {

                list.add(OreDictionary.getOres(oreClass).get(0));

            } else {
                if (!list.contains(OreDictionary.getOres("gem" + temp).get(0))) {
                    list.add(OreDictionary.getOres("gem" + temp).get(0));
                }
            }

        }
        if (oreClass.startsWith("ore"))
            if (Loader.isModLoaded("Thaumcraft")) {
                addOreDictionaryFirstIfPresent(list, "shardAir");
                addOreDictionaryFirstIfPresent(list, "shardEarth");
                addOreDictionaryFirstIfPresent(list, "shardEntropy");
                addOreDictionaryFirstIfPresent(list, "shardFire");
                addOreDictionaryFirstIfPresent(list, "shardOrder");
                addOreDictionaryFirstIfPresent(list, "shardWater");
                addOreDictionaryFirstIfPresent(list, "gemAmber");
                addOreDictionaryFirstIfPresent(list, "clusterCinnabar");
            }
        if (oreClass.startsWith("gem")) {
            String temp = oreClass.substring(3);
            String orename = "ore" + temp;

            list.removeAll(OreDictionary.getOres(orename));
            list.add(OreDictionary.getOres(oreClass).get(0));

        }
    }

    @Mod.EventHandler
    public void load(final FMLInitializationEvent event) {

        if (Config.HUB)
            new com.denfop.handler.TickHandlerIU();


        if (Config.newsystem)
            initENet();
        if (Loader.isModLoaded("Waila"))
            FMLInterModComms.sendMessage("Waila", "register",
                    "com.denfop.integration.waila.WailaHandler.callbackRegister");
        if (Loader.isModLoaded("modtweaker2"))
            CTCore.register();
        if (!Config.disableUpdateCheck) {
            EventUpdate updateChecker = new EventUpdate();
            FMLCommonHandler.instance().bus().register(updateChecker);
            MinecraftForge.EVENT_BUS.register(updateChecker);
        }
        if (Loader.isModLoaded("neresources")) {
            NeiInit init = new NeiInit();
            init.init();
        }
    }

    @Mod.EventHandler
    public void onServerStarted(FMLServerStartedEvent event) {
        EventUpdate.onServerStarted();
    }

    @EventHandler
    public void onMissingMappings(FMLMissingMappingsEvent event) {
        BlocksItems.onMissingMappings(event);
    }

    @Mod.EventHandler
    public void Init(final FMLInitializationEvent event) {
        proxy.registerEvents();
        proxy.registerRecipe();
        ItemUpgradePanelKit.EnumSolarPanelsKit.registerkit();
        EnumQuarryModules.register();
        EnumType.register();
        EnumUpgradesMultiMachine.register();
        EnumSpawnerModules.register();
        new IULoot();

    }

    @Mod.EventHandler
    public void afterModsLoaded(final FMLPostInitializationEvent event) {
        proxy.registerRenderers();
        if (Loader.isModLoaded("Forestry"))
            FIntegration.init();
        if (Loader.isModLoaded("harvestcraft"))
            PamsIntegration.init();
        if (Loader.isModLoaded("CompactSolars"))
            CompactSolarIntegration.init();
        if (Loader.isModLoaded("EMT"))
            EMTIntegration.init();
        if (Loader.isModLoaded("wirelessindustry"))
            WirelessIntegration.init();
        if (Config.advloaded)
            AdvFix.init();
    }

    @SubscribeEvent
    public void onPlayerLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (proxy.isSimulating()) {
            keyboard.removePlayerReferences(event.player);
        }
    }
}
