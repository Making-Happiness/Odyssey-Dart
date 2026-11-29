import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import '../layers/offline_tile_layer.dart';
import '../models/map_pin.dart';
import '../services/offline_map_data.dart';
import 'map_controls.dart';
import 'map_pin_actions.dart';
import 'map_pin_layer.dart';
import 'offline_feedback.dart';
import 'offline_search.dart';

class OfflineMapSurface extends StatelessWidget {
  const OfflineMapSurface({
    super.key,
    required this.controller,
    required this.options,
    required this.data,
    required this.actions,
    required this.layers,
    required this.showZoomControls,
    required this.controlsTop,
    required this.attributionBottom,
    this.candidate,
  });
  final MapController controller;
  final MapOptions options;
  final OfflineMapData data;
  final MapPinActions actions;
  final List<Widget> layers;
  final bool showZoomControls;
  final double controlsTop;
  final double attributionBottom;
  final MapPin? candidate;

  @override
  Widget build(BuildContext context) => Stack(
    children: [
      FlutterMap(
        mapController: controller,
        options: options,
        children: [
          OfflineTileLayer(key: ObjectKey(data.source), source: data.source!),
          ...layers,
          MapPinLayer(
            pins: data.pins,
            candidate: candidate,
            onTap: (pin) => actions.edit(context, pin.point, existing: pin),
          ),
        ],
      ),
      Positioned(
        top: controlsTop,
        left: 16,
        right: 80,
        child: OfflineSearch(
          key: ObjectKey(data.places),
          index: data.places!,
          pinCount: data.pins.length,
          onSelected: (place) => actions.selectPlace(context, place),
          onSavedPins: () => actions.saved(context),
        ),
      ),
      if (showZoomControls)
        Positioned(
          top: controlsTop + 64,
          right: 16,
          child: MapZoomButtons(controller: controller),
        ),
      Positioned(
        left: 16,
        right: 16,
        bottom: attributionBottom + 36,
        child: Align(
          alignment: Alignment.centerLeft,
          child: OfflineFeedback(source: data.source!, onRetry: data.load),
        ),
      ),
      Positioned(
        left: 16,
        right: 16,
        bottom: attributionBottom,
        child: const Align(
          alignment: Alignment.centerLeft,
          child: MapAttribution(),
        ),
      ),
    ],
  );
}

class OfflinePackState extends StatelessWidget {
  const OfflinePackState({
    super.key,
    required this.loading,
    required this.onRetry,
    this.problem,
  });
  final bool loading;
  final String? problem;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) => ColoredBox(
    color: Theme.of(context).colorScheme.surface,
    child: Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (loading)
              const CircularProgressIndicator()
            else
              const Icon(Icons.map_outlined, size: 48),
            const SizedBox(height: 16),
            Text(
              problem ?? 'Opening offline map…',
              textAlign: TextAlign.center,
            ),
            if (!loading)
              TextButton(onPressed: onRetry, child: const Text('Retry')),
          ],
        ),
      ),
    ),
  );
}
