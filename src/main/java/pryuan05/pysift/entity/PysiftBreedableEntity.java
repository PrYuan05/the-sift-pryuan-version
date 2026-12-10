package pryuan05.pysift.entity;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.level.Level;
import pryuan05.pysift.sound.ModSounds;

import java.util.List;

/**
 * 可繁殖友善生物的共用基底（繼承原版 {@link Animal} 並整合 GeckoLib 動畫與語音），
 * 讓親暱獸（Nuzzle）、藏寶小鬼（Lootkin）擁有完整的原版繁殖、愛心、幼體跟隨父母與長大機制。
 */
public abstract class PysiftBreedableEntity extends Animal implements GeoEntity {
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    protected PysiftBreedableEntity(EntityType<? extends Animal> entityType, Level level) {
        super(entityType, level);
    }

    public String getEntityIdName() {
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(this.getType());
        return id != null ? id.getPath() : "mob";
    }

    protected List<String> skillAnimations() {
        return List.of();
    }

    protected String voiceName() {
        return getEntityIdName();
    }

    public boolean voice(String kind, float volume) {
        SoundEvent sound = ModSounds.voice(voiceName(), kind);
        if (sound == null || this.level().isClientSide()) {
            return false;
        }
        this.playSound(sound, this.getSoundVolume() * volume, this.getVoicePitch());
        return true;
    }

    public boolean voice(String kind) {
        return voice(kind, 1.0f);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        SoundEvent s = ModSounds.voice(voiceName(), "ambient");
        return s != null ? s : super.getAmbientSound();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        SoundEvent s = ModSounds.voice(voiceName(), "hurt");
        return s != null ? s : super.getHurtSound(source);
    }

    @Override
    protected SoundEvent getDeathSound() {
        SoundEvent s = ModSounds.voice(voiceName(), "death");
        return s != null ? s : super.getDeathSound();
    }

    /** 幼體出生時隨機繼承其中一位親代的氣候變體標籤（若有強制標籤）。 */
    protected void inheritClimate(AgeableMob child, AgeableMob partner) {
        if (child == null) {
            return;
        }
        AgeableMob chosen = this.random.nextBoolean() ? this : partner;
        int c = ClimateVariant.of(chosen);
        if (c == ClimateVariant.TROPICAL) {
            child.addTag("climate_tropical");
        } else if (c == ClimateVariant.COLD) {
            child.addTag("climate_cold");
        }
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        String id = getEntityIdName();
        controllers.add(new AnimationController<>("main", 4, state -> {
            if (state.isMoving()) {
                return state.setAndContinue(RawAnimation.begin().thenLoop("animation." + id + ".walk"));
            }
            return state.setAndContinue(RawAnimation.begin().thenLoop("animation." + id + ".idle"));
        }));
        List<String> skills = skillAnimations();
        if (!skills.isEmpty()) {
            AnimationController<PysiftBreedableEntity> skill = new AnimationController<>("skill", 2, state -> PlayState.STOP);
            for (String name : skills) {
                skill.triggerableAnim(name, RawAnimation.begin().thenPlay("animation." + id + "." + name));
            }
            controllers.add(skill);
        }
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }
}
