package com.denfop.integration.de;

import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.util.Locale;

/** Small replacements for formatting helpers formerly supplied by Brandon's Core. */
final class DECompat {
    private static final ThreadLocal<DecimalFormat> NUMBER_FORMAT = ThreadLocal.withInitial(() -> {
        DecimalFormat format = new DecimalFormat("#,##0.##", DecimalFormatSymbols.getInstance(Locale.US));
        format.setGroupingUsed(true);
        return format;
    });

    private DECompat() {}

    static String formatNumber(double value) {
        return NUMBER_FORMAT.get().format(value);
    }

    static String addCommas(double value) {
        return NUMBER_FORMAT.get().format(value);
    }

    static double round(double value, double multiplier) {
        return Math.round(value * multiplier) / multiplier;
    }
}
