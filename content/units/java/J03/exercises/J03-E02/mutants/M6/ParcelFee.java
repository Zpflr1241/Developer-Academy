public class ParcelFee {
    /** 크기 등급의 기본 요금. 정의되지 않은 등급이면 -1. */
    public static int baseFee(char size) {
        return switch (size) {
            case 'S' -> 3000;
            case 'M' -> 4000;
            case 'L' -> 6000;
            default -> -1;
        };
    }

    /** 기본 요금 + 지역 추가 요금 + 무게 추가 요금. 정의되지 않은 입력이 하나라도 있으면 -1. */
    public static int totalFee(char size, int region, int weightKg) {
        int base = baseFee(size);
        int regionFee = switch (region) {
            case 1, 2 -> 0;
            case 3 -> 1000;
            case 4, 5 -> 3000;
            default -> -1;
        };
        int weightFee;
        if (weightKg < 1 || weightKg > 30) {
            weightFee = -1;
        } else if (weightKg <= 5) {
            weightFee = 0;
        } else if (weightKg <= 10) {
            weightFee = 1000;
        } else if (weightKg <= 20) {
            weightFee = 2000;
        } else {
            weightFee = 4000;
        }
        if (base < 0 || regionFee < 0 || weightFee < 0) {
            return -1;
        }
        return base + regionFee + weightFee;
    }
}
