package pryuan05.pysift.entity.mob;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.BreedGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.FollowParentGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import org.jspecify.annotations.Nullable;
import pryuan05.pysift.entity.ModEntities;
import pryuan05.pysift.entity.PysiftBreedableEntity;
import pryuan05.pysift.item.ModItems;
import pryuan05.pysift.progression.SiftFarming;
import pryuan05.pysift.progression.StoryTriggers;

/**
 * 掠奪精（逃跑地精，可繁殖）：極快、膽小，12 格內看到玩家就逃；
 * 但手持閃亮寶物（金錠、紫水晶碎片、隙浮金錠）時不會逃跑，反而會被吸引並可餵食繁殖出專屬幼體造型的掠奪精幼體！
 * 掠奪精幼體看到地上掉落的金粒或紫水晶會跑去撿起來玩，並回贈一份隙浮小道具！
 */
public class LootkinEntity extends PysiftBreedableEntity {
    private int tradeCooldown;

    public LootkinEntity(EntityType<? extends Animal> entityType, Level level) {
        super(entityType, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Animal.createAnimalAttributes()
                .add(Attributes.MAX_HEALTH, 20.0)
                .add(Attributes.MOVEMENT_SPEED, 0.38);
    }

    public static boolean isBreedingFood(ItemStack stack) {
        return stack.is(Items.GOLD_INGOT) || stack.is(Items.AMETHYST_SHARD) || stack.is(ModItems.SIFTITE_INGOT);
    }

    private static boolean holdingTreasure(Player p) {
        return isBreedingFood(p.getMainHandItem()) || isBreedingFood(p.getOffhandItem())
                || p.getMainHandItem().is(Items.GOLD_NUGGET) || p.getOffhandItem().is(Items.GOLD_NUGGET);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Player.class, 12.0f, 1.1, 1.4,
                e -> e instanceof Player p && !p.isSpectator() && !p.isCreative() && !holdingTreasure(p)));
        this.goalSelector.addGoal(2, new PanicGoal(this, 1.4));
        this.goalSelector.addGoal(3, new BreedGoal(this, 1.0));
        this.goalSelector.addGoal(4, new TemptGoal(this, 1.15, LootkinEntity::isBreedingFood, false));
        this.goalSelector.addGoal(5, new BabyLootkinTradeGoal());
        this.goalSelector.addGoal(6, new FollowParentGoal(this, 1.2));
        this.goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 1.0));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
    }

    @Override
    public boolean isFood(ItemStack stack) {
        return isBreedingFood(stack);
    }

    @Override
    public @Nullable AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) {
        LootkinEntity baby = ModEntities.LOOTKIN.create(level, EntitySpawnReason.BREEDING);
        inheritClimate(baby, partner);
        StoryTriggers.nearbyBabyBred(level, this.position(), "lootkin");
        return baby;
    }

    private int fleeCooldown;

    /** 看到沒有拿寶物的玩家就叮叮噹噹地逃跑。 */
    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (tradeCooldown > 0) {
            tradeCooldown--;
        }
        if (fleeCooldown > 0) {
            fleeCooldown--;
        } else if (level.getNearestPlayer(this, 12.0) instanceof Player p && !p.isCreative() && !p.isSpectator() && !holdingTreasure(p)) {
            voice("flee");
            fleeCooldown = 60 + this.random.nextInt(40);
        }
    }

    /** 掠奪精幼體好奇撿起地上的金粒／紫水晶玩，並開心回贈隙浮小道具！ */
    private class BabyLootkinTradeGoal extends Goal {
        private ItemEntity shiny;
        private int timeout;

        BabyLootkinTradeGoal() {
            this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        private boolean isShiny(ItemEntity e) {
            if (!e.isAlive() || e.hasPickUpDelay()) {
                return false;
            }
            ItemStack st = e.getItem();
            return st.is(Items.GOLD_NUGGET) || st.is(Items.AMETHYST_SHARD);
        }

        @Override
        public boolean canUse() {
            if (!isBaby() || tradeCooldown > 0 || random.nextInt(10) != 0) {
                return false;
            }
            List<ItemEntity> items = level().getEntitiesOfClass(ItemEntity.class, getBoundingBox().inflate(7.0, 2.0, 7.0), this::isShiny);
            shiny = items.stream().min(Comparator.comparingDouble(LootkinEntity.this::distanceToSqr)).orElse(null);
            return shiny != null;
        }

        @Override
        public boolean canContinueToUse() {
            return isBaby() && shiny != null && shiny.isAlive() && timeout > 0;
        }

        @Override
        public void start() {
            timeout = 120;
            getNavigation().moveTo(shiny, 1.25);
        }

        @Override
        public void stop() {
            shiny = null;
            getNavigation().stop();
        }

        @Override
        public void tick() {
            timeout--;
            if (shiny == null) {
                return;
            }
            getLookControl().setLookAt(shiny, 30.0f, 30.0f);
            if (distanceToSqr(shiny) < 2.25 && level() instanceof ServerLevel server) {
                shiny.getItem().shrink(1);
                if (shiny.getItem().isEmpty()) {
                    shiny.discard();
                }
                playSound(SoundEvents.AMETHYST_BLOCK_CHIME, 0.9f, 1.55f);
                server.sendParticles(ParticleTypes.HAPPY_VILLAGER, getX(), getY() + 0.5, getZ(), 6, 0.25, 0.2, 0.25, 0.02);
                ItemStack gift = switch (random.nextInt(5)) {
                    case 0 -> new ItemStack(SiftFarming.SOUL_BERRIES, 1 + random.nextInt(2));
                    case 1 -> new ItemStack(Items.GLOW_LICHEN, 2);
                    case 2 -> new ItemStack(Items.IRON_NUGGET, 2 + random.nextInt(3));
                    case 3 -> new ItemStack(Items.GLOWSTONE_DUST, 1 + random.nextInt(2));
                    default -> new ItemStack(ModItems.CHAROITE, 1);
                };
                spawnAtLocation(server, gift, 0.35f);
                tradeCooldown = 160;
                shiny = null;
            } else if (getNavigation().isDone()) {
                getNavigation().moveTo(shiny, 1.25);
            }
        }
    }
}
