import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';

class MapZoomButtons extends StatelessWidget {
  const MapZoomButtons({super.key, required this.controller});
  final MapController controller;

  @override
  Widget build(BuildContext context) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      for (final delta in [1.0, -1.0])
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: IconButton.filledTonal(
            tooltip: delta > 0 ? 'Zoom in' : 'Zoom out',
            icon: Icon(delta > 0 ? Icons.add : Icons.remove),
            onPressed: () {
              final camera = controller.camera;
              controller.move(
                camera.center,
                (camera.zoom + delta).clamp(3, 16),
              );
            },
          ),
        ),
    ],
  );
}

class MapAttribution extends StatelessWidget {
  const MapAttribution({super.key});

  @override
  Widget build(BuildContext context) => Material(
    color: Theme.of(context).colorScheme.surface.withValues(alpha: 0.94),
    borderRadius: BorderRadius.circular(8),
    child: const Padding(
      padding: EdgeInsets.symmetric(horizontal: 8, vertical: 5),
      child: Text(
        '© OpenStreetMap contributors · Protomaps · GeoNames',
        style: TextStyle(fontSize: 11),
      ),
    ),
  );
}
