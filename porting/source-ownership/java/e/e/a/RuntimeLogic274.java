package e.e.a;

import org.json.JSONObject;

/** Pure calculations shared by existing Shorts and catalog entry points. */
final class RuntimeLogic274 {
    private RuntimeLogic274() {}

    static long randomRank(String id, long seed) {
        for (int i = 0; i < id.length(); i++) {
            seed ^= id.charAt(i);
            seed *= 0x100000001b3L;
        }
        long mixed = (seed ^ (seed >>> 30)) * -0x40a7b892e31b1a47L;
        mixed = (mixed ^ (mixed >>> 27)) * -0x6b2fb644ecceee15L;
        return mixed ^ (mixed >>> 31);
    }

    static int commentCount(JSONObject root, JSONObject video) {
        JSONObject count;
        int value;
        if (video != null && (count = video.optJSONObject("count")) != null) {
            value = count.optInt("comment", -1);
            if (value >= 0) return value;
        }
        if (root != null && (count = root.optJSONObject("count")) != null) {
            value = count.optInt("comment", -1);
            if (value >= 0) return value;
        }
        if (video != null) {
            value = video.optInt("commentCount", -1);
            if (value >= 0) return value;
        }
        if (root != null) {
            value = root.optInt("commentCount", -1);
            if (value >= 0) return value;
        }
        return -1;
    }

    static boolean folderMiddle(float y, int height) {
        return height > 0 && y >= 0.25f * height && y <= height * 0.75f;
    }

    static boolean canMoveInto(int from, int to) {
        return from == 2 && to == 1;
    }

    static boolean wraps(int width, int current, int next, int spacing) {
        return current + next + spacing > width;
    }
}
