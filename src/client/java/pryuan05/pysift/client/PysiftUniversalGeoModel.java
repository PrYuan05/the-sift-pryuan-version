package pryuan05.pysift.client;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Entity;
import pryuan05.pysift.PySift;
import pryuan05.pysift.entity.ClimateVariant;

import java.util.Set;

public class PysiftUniversalGeoModel<T extends Entity & GeoEntity> extends DefaultedEntityGeoModel<T> {
    /** 擁有專屬幼年模型（由成體模型重塑比例並完整沿用原版風格貼圖）的生物。 */
    public static final Set<String> BABY_MODELS = Set.of("nuzzle", "slabber", "echo_golem", "lootkin");
    private final boolean hasBabyModel;
    private final Identifier babyModel;
    /** 有氣候變體模型的幼體：[1] 熱帶幼體、[2] 寒帶幼體；沒有則為 null。 */
    private final Identifier[] babyClimateModels;
    /** 氣候變體的貼圖：[0] 原樣、[1] 熱帶、[2] 寒帶（textures/entity/<id>_tropical.png、_cold.png）。 */
    private final Identifier[] climateTextures;
    /** 有變體模型時：[1] 熱帶、[2] 寒帶的模型；沒有則為 null。 */
    private final Identifier[] climateModels;

    public PysiftUniversalGeoModel(String entityId) {
        super(PySift.id(entityId));
        this.hasBabyModel = BABY_MODELS.contains(entityId);
        this.babyModel = hasBabyModel ? PySift.id("entity/" + entityId + "_baby") : null;
        boolean hasClimateModel = ClimateVariant.VARIANT_MODELS.contains(entityId);
        climateModels = hasClimateModel ? new Identifier[]{null,
                PySift.id("entity/" + entityId + "_tropical"), PySift.id("entity/" + entityId + "_cold")} : null;
        babyClimateModels = (hasBabyModel && hasClimateModel) ? new Identifier[]{null,
                PySift.id("entity/" + entityId + "_tropical_baby"), PySift.id("entity/" + entityId + "_cold_baby")} : null;
        climateTextures = new Identifier[]{null,
                PySift.id("textures/entity/" + entityId + ClimateVariant.suffix(ClimateVariant.TROPICAL) + ".png"),
                PySift.id("textures/entity/" + entityId + ClimateVariant.suffix(ClimateVariant.COLD) + ".png")};
    }

    @Override
    public Identifier getModelResource(GeoRenderState renderState) {
        int climate = renderState.getOrDefaultGeckolibData(PysiftUniversalGeoRenderer.CLIMATE, ClimateVariant.NORMAL);
        if (hasBabyModel && renderState.getOrDefaultGeckolibData(PysiftUniversalGeoRenderer.BABY, false)) {
            if (babyClimateModels != null && (climate == ClimateVariant.TROPICAL || climate == ClimateVariant.COLD)) {
                return babyClimateModels[climate];
            }
            return babyModel;
        }
        if (climateModels != null && (climate == ClimateVariant.TROPICAL || climate == ClimateVariant.COLD)) {
            return climateModels[climate];
        }
        return super.getModelResource(renderState);
    }

    @Override
    public Identifier getTextureResource(GeoRenderState renderState) {
        int climate = renderState.getOrDefaultGeckolibData(PysiftUniversalGeoRenderer.CLIMATE, ClimateVariant.NORMAL);
        if (climate == ClimateVariant.TROPICAL || climate == ClimateVariant.COLD) {
            return climateTextures[climate];
        }
        return super.getTextureResource(renderState);
    }
}
